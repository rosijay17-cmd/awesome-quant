#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// Research port of "ORB MES research v7" (TradingView) + order-flow / DOM confirmation.
// V4 = V3 + pullback lines printed as they resolve (V3 only printed at teardown, which the backtest result misses).
// V3 adds a 60-minute series: HtfMode 4 = last completed 1H close on the trade side of the 1H EMA20;
// HtfMode 5 = that AND the 1H EMA20 sloping the trade way (now vs 3 bars ago). Research only, Backtest account.
// B = ModeBase 0; B-opt = ModeBase 0, HtfMode 3, BeR 1; C = ModeBase 3, UseEr true, BeR 1.
// Order-flow delta needs Tick Replay (historical bid/ask tagging). Book imbalance is live-only.
namespace NinjaTrader.NinjaScript.Strategies
{
    public class OrbMesDomV4 : Strategy
    {
        private TimeZoneInfo etz;
        private double orH, orL, widthPct, sOpen, path, cumDel, wOpen, ePx, eRisk, pdh, pdl, rthH, rthL;
        private bool orReady, traded, beDone, haveRth;
        // pullback study (LogPullbacks): path after each signal, measured independently of the trade
        private bool pbOn, pbTouch1R, pbHalfBar, pbLevel; private int pbDir, pbBars; private double pbPx, pbR, pbLvl, pbHalf, pbMae1, pbMae2; private string pbDate;
        private System.Text.StringBuilder pbOut = new System.Text.StringBuilder();
        private DateTime lastWeekKey = DateTime.MinValue;
        private Dictionary<long, double[]> flow = new Dictionary<long, double[]>();
        private long[] bidSz = new long[10];
        private long[] askSz = new long[10];
        private int skipNoFlow, skipFlow, skipBook;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "OrbMesDomV4";
                Description = "ORB MES research port with order-flow (SuperDOM) confirmation. Research only.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;
                ModeBase = 0; UseEr = false; ErMin = 0.30; BeR = 0; HtfMode = 0;
                WMin = 0.15; WMax = 0.80;
                UseOrderFlow = false; RequireSessionDelta = false; MinBarDeltaPct = 0;
                UseBookImbalance = false; BookLevels = 5; MinBookRatio = 1.2;
                TradeFromYmd = 0; TradeToYmd = 0; LogPullbacks = false;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Day, 1);
                AddDataSeries(BarsPeriodType.Minute, 240);
                AddDataSeries(BarsPeriodType.Minute, 60);
            }
            else if (State == State.DataLoaded)
            {
                try { etz = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); }
                catch { etz = TimeZoneInfo.Local; }
            }
            else if (State == State.Terminated)
            {
                if (LogPullbacks && pbOut.Length > 0)
                {
                    Print("PBSTATS_BEGIN\n" + pbOut.ToString() + "PBSTATS_END");
                    try { System.IO.File.AppendAllText(System.IO.Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "orb_pullback_stats.csv"), pbOut.ToString()); } catch { }
                }
                if (UseOrderFlow || UseBookImbalance)
                    Print(string.Format("OrbMesDomV4 skips: noFlowData={0} flowDisagree={1} bookDisagree={2}", skipNoFlow, skipFlow, skipBook));
            }
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etz);
        }

        private long BucketKey(DateTime t)
        {
            int p = BarsPeriod.Value;
            DateTime fl = new DateTime(t.Year, t.Month, t.Day, t.Hour, t.Minute - t.Minute % p, 0);
            DateTime end = t > fl ? fl.AddMinutes(p) : fl;
            return end.Ticks;
        }

        protected override void OnMarketData(MarketDataEventArgs e)
        {
            if (!UseOrderFlow || e.MarketDataType != MarketDataType.Last) return;
            if (e.Ask <= 0 || e.Bid <= 0) return;
            long k = BucketKey(e.Time);
            double[] v;
            if (!flow.TryGetValue(k, out v)) { v = new double[2]; flow[k] = v; }
            if (e.Price >= e.Ask) v[0] += e.Volume;
            else if (e.Price <= e.Bid) v[1] += e.Volume;
        }

        protected override void OnMarketDepth(MarketDepthEventArgs e)
        {
            if (!UseBookImbalance || e.Position < 0 || e.Position >= 10) return;
            long[] side = e.MarketDataType == MarketDataType.Bid ? bidSz : (e.MarketDataType == MarketDataType.Ask ? askSz : null);
            if (side == null) return;
            if (e.Operation == Operation.Remove) side[e.Position] = 0;
            else side[e.Position] = e.Volume;
        }

        private double BookRatio(bool isLong)
        {
            long b = 0, a = 0;
            int n = Math.Min(BookLevels, 10);
            for (int i = 0; i < n; i++) { b += bidSz[i]; a += askSz[i]; }
            if (a <= 0 || b <= 0) return 0;
            return isLong ? (double)b / a : (double)a / b;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0) return;
            if (CurrentBars[0] < 2 || CurrentBars[1] < 21 || CurrentBars[2] < 21 || CurrentBars[3] < 24) return;

            DateTime closeEt = ToEt(Time[0]);
            DateTime startEt = closeEt.AddMinutes(-BarsPeriod.Value);
            int hm = startEt.Hour * 100 + startEt.Minute;
            int hmEnd = closeEt.Hour * 100 + closeEt.Minute;

            if (Bars.IsFirstBarOfSession)
            {
                if (haveRth) { pdh = rthH; pdl = rthL; }
                orH = double.NaN; orL = double.NaN; widthPct = double.NaN;
                orReady = false; traded = false; sOpen = double.NaN; path = 0; cumDel = 0;
                rthH = double.MinValue; rthL = double.MaxValue;
                if (flow.Count > 500) flow.Clear();
            }

            double barDel = 0, barVol = 0; bool hasFlow = false;
            double[] fv;
            if (flow.TryGetValue(Time[0].Ticks, out fv)) { barDel = fv[0] - fv[1]; barVol = fv[0] + fv[1]; hasFlow = barVol > 0; }

            if (hm >= 930 && hm < 1615)
            {
                if (double.IsNaN(sOpen))
                {
                    sOpen = Open[0]; path += Math.Abs(Close[0] - Open[0]);
                    DateTime wk = startEt.Date.AddDays(-(int)startEt.DayOfWeek);
                    if (wk != lastWeekKey) { wOpen = Open[0]; lastWeekKey = wk; }
                }
                else path += Math.Abs(Close[0] - Close[1]);
                cumDel += barDel;
                rthH = Math.Max(rthH, High[0]); rthL = Math.Min(rthL, Low[0]); haveRth = true;
            }
            double er = path > 0 ? Math.Abs(Close[0] - sOpen) / path : 0;

            if (pbOn)   // follow the signal: depth of pullback (in R) before +1R and before +2R, outcome = 2R or OR-mid first
            {
                pbBars++;
                double adv = pbDir > 0 ? (pbPx - Low[0]) / pbR : (High[0] - pbPx) / pbR;
                double fav = pbDir > 0 ? (High[0] - pbPx) / pbR : (pbPx - Low[0]) / pbR;
                bool hitStop = adv >= 1.0, hit2 = fav >= 2.0;
                if (!pbTouch1R) pbMae1 = Math.Max(pbMae1, Math.Min(adv, 1.0));
                pbMae2 = Math.Max(pbMae2, Math.Min(adv, 1.0));
                if (pbDir > 0 ? Low[0] <= pbHalf : High[0] >= pbHalf) pbHalfBar = true;
                if (pbDir > 0 ? Low[0] <= pbLvl : High[0] >= pbLvl) pbLevel = true;
                if (fav >= 1.0) pbTouch1R = true;
                string res = null;
                if (hitStop && hit2) res = "both_same_bar";
                else if (hitStop) res = "stop";
                else if (hit2) res = "2R";
                else if (hm >= 1545) res = "time";
                if (res != null)
                {
                    string pbLine = string.Format("{0},{1},{2:F2},{3:F2},{4},{5:F3},{6:F3},{7},{8},{9}",
                        pbDate, pbDir > 0 ? "L" : "S", pbPx, pbR, res, pbMae1, pbMae2, pbHalfBar ? 1 : 0, pbLevel ? 1 : 0, pbBars);
                    pbOut.AppendLine(pbLine);
                    Print("PB|" + pbLine);   // printed immediately: the backtest result captures output before teardown
                    pbOn = false;
                }
            }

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
            double h4c = Closes[2][0];
            double h4e = EMA(BarsArray[2], 20)[0];
            bool h4Up = h4c > h4e, h4Dn = h4c < h4e;
            bool candUp = Close[0] > wOpen && Close[0] > sOpen;
            bool candDn = Close[0] < wOpen && Close[0] < sOpen;
            double h1c = Closes[3][0];
            double h1e = EMA(BarsArray[3], 20)[0];
            double h1e3 = EMA(BarsArray[3], 20)[3];
            bool h1Up = h1c > h1e, h1Dn = h1c < h1e;
            if (HtfMode == 4 || HtfMode == 5)
            {
                bool okL = h1Up && (HtfMode == 4 || h1e > h1e3);
                bool okS = h1Dn && (HtfMode == 4 || h1e < h1e3);
                h4Up = okL; h4Dn = okS;   // reuse the HtfMode 1 path below
            }
            int hm2 = HtfMode >= 4 ? 1 : HtfMode;
            bool htfL = hm2 == 0 || (hm2 == 1 && h4Up) || (hm2 == 2 && candUp) || (hm2 == 3 && h4Up && candUp);
            bool htfS = hm2 == 0 || (hm2 == 1 && h4Dn) || (hm2 == 2 && candDn) || (hm2 == 3 && h4Dn && candDn);
            bool longOK = dC > dE && htfL;
            bool shortOK = dC < dE && htfS;
            bool longSig = Close[0] > orH && (ModeBase != 3 || Close[0] > pdh);
            bool shortSig = Close[0] < orL && (ModeBase != 3 || Close[0] < pdl);
            bool erOk = !UseEr || er >= ErMin;

            bool goL = longOK && longSig && erOk;
            bool goS = !goL && shortOK && shortSig && erOk;
            if (!goL && !goS) return;

            if (UseOrderFlow)
            {
                if (!hasFlow) { skipNoFlow++; traded = true; return; }
                double pct = barDel / barVol * 100;
                bool ok = goL ? (barDel > 0 && pct >= MinBarDeltaPct && (!RequireSessionDelta || cumDel > 0))
                              : (barDel < 0 && -pct >= MinBarDeltaPct && (!RequireSessionDelta || cumDel < 0));
                if (!ok) { skipFlow++; traded = true; return; }
            }
            if (UseBookImbalance && State == State.Realtime)
            {
                if (BookRatio(goL) < MinBookRatio) { skipBook++; return; }
            }

            double mid = (orH + orL) / 2;
            if (LogPullbacks && !pbOn)
            {
                pbOn = true; pbDir = goL ? 1 : -1; pbPx = Close[0]; pbR = Math.Abs(Close[0] - mid); pbBars = 0;
                pbLvl = goL ? (ModeBase == 3 ? Math.Max(orH, pdh) : orH) : (ModeBase == 3 ? Math.Min(orL, pdl) : orL);
                pbHalf = (High[0] + Low[0]) / 2; pbMae1 = 0; pbMae2 = 0; pbTouch1R = false; pbHalfBar = false; pbLevel = false;
                pbDate = closeEt.ToString("yyyy-MM-dd HH:mm");
            }
            if (goL)
            {
                eRisk = Close[0] - mid; ePx = Close[0]; beDone = false;
                SetStopLoss("L", CalculationMode.Price, mid, false);
                SetProfitTarget("L", CalculationMode.Price, Close[0] + 2 * eRisk);
                EnterLong(1, "L");
            }
            else
            {
                eRisk = mid - Close[0]; ePx = Close[0]; beDone = false;
                SetStopLoss("S", CalculationMode.Price, mid, false);
                SetProfitTarget("S", CalculationMode.Price, Close[0] - 2 * eRisk);
                EnterShort(1, "S");
            }
            traded = true;
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Base: 0 ORB, 3 ORB+PDH/PDL", Order = 1, GroupName = "ORB")]
        public int ModeBase { get; set; }
        [NinjaScriptProperty][Display(Name = "Use efficiency ratio", Order = 2, GroupName = "ORB")]
        public bool UseEr { get; set; }
        [NinjaScriptProperty][Display(Name = "Min efficiency ratio", Order = 3, GroupName = "ORB")]
        public double ErMin { get; set; }
        [NinjaScriptProperty][Display(Name = "Breakeven at R (0 off)", Order = 4, GroupName = "ORB")]
        public double BeR { get; set; }
        [NinjaScriptProperty][Display(Name = "HTF: 0 off,1 4H EMA,2 W+D candle,3 both,4 1H EMA,5 1H EMA+slope", Order = 5, GroupName = "ORB")]
        public int HtfMode { get; set; }
        [NinjaScriptProperty][Display(Name = "Min OR width %", Order = 6, GroupName = "ORB")]
        public double WMin { get; set; }
        [NinjaScriptProperty][Display(Name = "Max OR width %", Order = 7, GroupName = "ORB")]
        public double WMax { get; set; }
        [NinjaScriptProperty][Display(Name = "Order-flow: breakout bar delta agrees (Tick Replay)", Order = 1, GroupName = "SuperDOM confirmation")]
        public bool UseOrderFlow { get; set; }
        [NinjaScriptProperty][Display(Name = "Order-flow: session cum delta agrees too", Order = 2, GroupName = "SuperDOM confirmation")]
        public bool RequireSessionDelta { get; set; }
        [NinjaScriptProperty][Display(Name = "Min bar delta % of bar volume", Order = 3, GroupName = "SuperDOM confirmation")]
        public double MinBarDeltaPct { get; set; }
        [NinjaScriptProperty][Display(Name = "Book imbalance (live/Sim only)", Order = 4, GroupName = "SuperDOM confirmation")]
        public bool UseBookImbalance { get; set; }
        [NinjaScriptProperty][Display(Name = "Book levels", Order = 5, GroupName = "SuperDOM confirmation")]
        public int BookLevels { get; set; }
        [NinjaScriptProperty][Display(Name = "Min book ratio (with-side / against-side)", Order = 6, GroupName = "SuperDOM confirmation")]
        public double MinBookRatio { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade from (yyyymmdd, 0 = off)", Order = 1, GroupName = "Window")]
        public int TradeFromYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade to, exclusive (yyyymmdd, 0 = off)", Order = 2, GroupName = "Window")]
        public int TradeToYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Log pullback study (research)", Order = 3, GroupName = "Window")]
        public bool LogPullbacks { get; set; }
        #endregion
    }
}
