#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// V4 (2026-12-22, approved by Jay: "Let's do 3 and deploy"): identical signal logic to V3. Changes:
//  - fixed quantity 3 MES (constant, not a property)
//  - AllowedAccount may be a comma-separated list; default = the three Daily EOD 50K evals 0012/0013/0014
//  - guards scaled x3: MaxDailyLossUsd 900 (inside Lucid's $1,200 daily loss limit), MaxDrawdownUsd 1350
//    (inside each account's room of >= $3,159 to its $48,000 floor on 2026-12-22)
// V3 (2026-12-21): identical to V2 except the daily series requests 300 bars explicitly (account-mode deploy
// loaded only ~3 days, so the 21-bar daily warm-up was never reached and V2 never traded). Signal logic unchanged.
// V2 (2026-12-21): identical to V1 except the daily series is forced to RTH trading hours (V1 used the
// primary series hours; NT8 account-mode deploy uses ETH). Signal logic unchanged.
// Live-safe ORB strategy C (MES): ORB + previous-day level + efficiency ratio + breakeven at 1R.
// Signal logic is identical to OrbMesDomV2 with ModeBase 3, UseEr true, ErMin 0.30, BeR 1, HtfMode 0,
// WMin 0.15, WMax 0.80 (frozen 2026-12-21, see FROZEN_SETTINGS_2026-12-21.md). Order-flow code removed.
// Safety (V4 authorized by Jay 2026-12-22 for LDE05096807890012/0013/0014 only):
//  - real-time orders only on an account listed in AllowedAccount; on any other account no real-time entries
//  - fixed quantity 3 contracts (not a property)
//  - stops opening new trades after MaxDailyLossUsd realized loss in a day, or when real-time equity falls
//    MaxDrawdownUsd below its peak since start (open trades keep their stop/target/time exit)
namespace NinjaTrader.NinjaScript.Strategies
{
    public class OrbMesLiveV4 : Strategy
    {
        private const int Qty = 3;
        private const int ModeBase = 3;
        private const bool UseEr = true;
        private const double ErMin = 0.30;
        private const double BeR = 1.0;
        private const double WMin = 0.15;
        private const double WMax = 0.80;

        private TimeZoneInfo etz;
        private double orH, orL, widthPct, sOpen, path, ePx, eRisk, pdh, pdl, rthH, rthL;
        private bool orReady, traded, beDone, haveRth, accountOk;
        private double rtPeak;
        private int lastHaltYmd;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "OrbMesLiveV4";
                Description = "ORB MES strategy C (PDH/PDL + ER 0.30 + BE 1R), 3 contracts, account-locked with loss guards.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                BarsRequiredToTrade = 20;
                StartBehavior = StartBehavior.WaitUntilFlat;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelCloseIgnoreRejects;
                IsInstantiatedOnEachOptimizationIteration = true;
                AllowedAccount = "LDE05096807890012,LDE05096807890013,LDE05096807890014";
                MaxDailyLossUsd = 900;
                MaxDrawdownUsd = 1350;
                TradeFromYmd = 0; TradeToYmd = 0;
            }
            else if (State == State.Configure)
            {
                // V2: daily series always on RTH hours, so results do not depend on the primary session
                AddDataSeries(null, new BarsPeriod { BarsPeriodType = BarsPeriodType.Day, Value = 1 }, 300, "CME US Index Futures RTH", null);
            }
            else if (State == State.DataLoaded)
            {
                try { etz = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); }
                catch { etz = TimeZoneInfo.Local; }
                accountOk = Account != null && (Account.Name == "Backtest" || Array.IndexOf((AllowedAccount ?? "").Replace(" ", "").Split(','), Account.Name) >= 0);
                rtPeak = 0;
            }
            else if (State == State.Realtime)
            {
                Print(string.Format("OrbMesLiveV4 realtime on account {0}: {1}", Account == null ? "?" : Account.Name,
                    accountOk ? "ORDERS ENABLED (3 contracts)" : "NOT the allowed account - no real-time entries"));
            }
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etz);
        }

        // Loss guards use real-time trades only, so the historical warm-up never trips them.
        private bool Halted(int ymd)
        {
            if (State != State.Realtime) return false;
            double cum = 0, today = 0;
            foreach (Trade t in SystemPerformance.RealTimeTrades)
            {
                double p = t.ProfitCurrency;
                cum += p;
                DateTime x = ToEt(t.Exit.Time);
                if (x.Year * 10000 + x.Month * 100 + x.Day == ymd) today += p;
            }
            rtPeak = Math.Max(rtPeak, cum);
            bool dd = MaxDrawdownUsd > 0 && rtPeak - cum >= MaxDrawdownUsd;
            bool day = MaxDailyLossUsd > 0 && -today >= MaxDailyLossUsd;
            if ((dd || day) && lastHaltYmd != ymd)
            {
                lastHaltYmd = ymd;
                Print(string.Format("OrbMesLiveV4 HALT new entries: drawdown {0:F0} (limit {1}), today {2:F0} (limit {3})",
                    rtPeak - cum, MaxDrawdownUsd, today, MaxDailyLossUsd));
            }
            return dd || day;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0) return;
            if (CurrentBars[0] < 2 || CurrentBars[1] < 21) return;

            DateTime closeEt = ToEt(Time[0]);
            DateTime startEt = closeEt.AddMinutes(-BarsPeriod.Value);
            int hm = startEt.Hour * 100 + startEt.Minute;
            int hmEnd = closeEt.Hour * 100 + closeEt.Minute;

            if (Bars.IsFirstBarOfSession)
            {
                if (haveRth) { pdh = rthH; pdl = rthL; }
                orH = double.NaN; orL = double.NaN; widthPct = double.NaN;
                orReady = false; traded = false; sOpen = double.NaN; path = 0;
                rthH = double.MinValue; rthL = double.MaxValue;
            }

            if (hm >= 930 && hm < 1615)
            {
                if (double.IsNaN(sOpen)) { sOpen = Open[0]; path += Math.Abs(Close[0] - Open[0]); }
                else path += Math.Abs(Close[0] - Close[1]);
                rthH = Math.Max(rthH, High[0]); rthL = Math.Min(rthL, Low[0]); haveRth = true;
            }
            double er = path > 0 ? Math.Abs(Close[0] - sOpen) / path : 0;

            if (hm >= 930 && hm <= 955)
            {
                orH = double.IsNaN(orH) ? High[0] : Math.Max(orH, High[0]);
                orL = double.IsNaN(orL) ? Low[0] : Math.Min(orL, Low[0]);
            }
            if (hmEnd == 1000 && !double.IsNaN(orH))
            {
                orReady = true;
                widthPct = (orH - orL) / Close[0] * 100;
            }

            // breakeven (checked at bar close, effective next bar)
            if (BeR > 0 && !beDone)
            {
                if (Position.MarketPosition == MarketPosition.Long && High[0] >= ePx + BeR * eRisk)
                { SetStopLoss("L", CalculationMode.Price, ePx, false); beDone = true; }
                else if (Position.MarketPosition == MarketPosition.Short && Low[0] <= ePx - BeR * eRisk)
                { SetStopLoss("S", CalculationMode.Price, ePx, false); beDone = true; }
            }

            if (hm == 1545 && Position.MarketPosition != MarketPosition.Flat)
            {
                if (Position.MarketPosition == MarketPosition.Long) ExitLong("time", "L");
                else ExitShort("time", "S");
                return;
            }

            int ymd = closeEt.Year * 10000 + closeEt.Month * 100 + closeEt.Day;
            if (TradeFromYmd > 0 && ymd < TradeFromYmd) return;
            if (TradeToYmd > 0 && ymd >= TradeToYmd) return;
            if (!orReady || traded || Position.MarketPosition != MarketPosition.Flat) return;
            bool inWin = hm >= 1000 && hm <= 1155;
            bool widthOk = widthPct >= WMin && widthPct <= WMax;
            if (!inWin || !widthOk) return;

            double dC = Closes[1][0];
            double dE = EMA(BarsArray[1], 20)[0];
            bool longOK = dC > dE;
            bool shortOK = dC < dE;
            bool longSig = Close[0] > orH && (ModeBase != 3 || Close[0] > pdh);
            bool shortSig = Close[0] < orL && (ModeBase != 3 || Close[0] < pdl);
            bool erOk = !UseEr || er >= ErMin;

            bool goL = longOK && longSig && erOk;
            bool goS = !goL && shortOK && shortSig && erOk;
            if (!goL && !goS) return;

            if (State == State.Realtime && (!accountOk || Halted(ymd))) { traded = true; return; }

            double mid = (orH + orL) / 2;
            if (goL)
            {
                eRisk = Close[0] - mid; ePx = Close[0]; beDone = false;
                SetStopLoss("L", CalculationMode.Price, mid, false);
                SetProfitTarget("L", CalculationMode.Price, Close[0] + 2 * eRisk);
                EnterLong(Qty, "L");
            }
            else
            {
                eRisk = mid - Close[0]; ePx = Close[0]; beDone = false;
                SetStopLoss("S", CalculationMode.Price, mid, false);
                SetProfitTarget("S", CalculationMode.Price, Close[0] - 2 * eRisk);
                EnterShort(Qty, "S");
            }
            traded = true;
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Allowed account (real-time orders)", Order = 1, GroupName = "Safety")]
        public string AllowedAccount { get; set; }
        [NinjaScriptProperty][Display(Name = "Max daily realized loss $ (stop new entries)", Order = 2, GroupName = "Safety")]
        public double MaxDailyLossUsd { get; set; }
        [NinjaScriptProperty][Display(Name = "Max drawdown from peak $ (stop new entries)", Order = 3, GroupName = "Safety")]
        public double MaxDrawdownUsd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade from (yyyymmdd, 0 = off)", Order = 1, GroupName = "Window")]
        public int TradeFromYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade to, exclusive (yyyymmdd, 0 = off)", Order = 2, GroupName = "Window")]
        public int TradeToYmd { get; set; }
        #endregion
    }
}
