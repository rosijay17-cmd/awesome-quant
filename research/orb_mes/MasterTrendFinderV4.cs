#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// Research only. Port of Jay's TradingView "MASTER TREND FINDER" (Pine v6) to NinjaTrader 8.
// Long (short is the mirror):
//   close > EMA(200), ADX(14,14) >= 20 and +DI > -DI,
//   fresh close above the prior 55-bar high (close[1] was at or below the prior level),
//   bar open inside 09:30-15:00 ET, flat, < MaxTradesPerSession accepted signals today,
//   at least CooldownBars bars since the last accepted signal.
//   Market entry on the next bar open. Initial stop = close - 3 ATR(14), trailed each bar
//   to max(stop, close - 3 ATR). Channel exit: close below the prior 20-bar low -> market exit.
// Pine holds positions overnight (no session exit); ExitOnClose = 0 matches that.
// V2 adds MaxBars: market exit once a trade has been open MaxBars bars (0 = off).
// V3 adds FlatHm: market exit on the last bar whose close lets the order fill by FlatHm ET (0 = off),
// so no position is carried through the 17:00 ET daily halt or the weekend.
// V4 adds entry blackouts: no new entry whose fill time (signal bar close, ET) falls in a blocked window.
//   Up to three windows Block1..3 (hhmm start inclusive, end exclusive; 0/0 = unused).
//   BlackoutSet > 0 selects a preset and overrides the windows (used for the research sweep):
//     1: 1000-1030 + 1130-1300   2: set 1 + 1330-1400   3: 1000-1030   4: 1130-1300
//     5: 1000-1015 + 1130-1300   6: 1000-1045 + 1130-1300   7: 1000-1030 + 1200-1300
// ATR / DMI / ADX use Wilder smoothing (RMA) as Pine's ta.atr and ta.dmi do.
namespace NinjaTrader.NinjaScript.Strategies
{
    public class MasterTrendFinderV4 : Strategy
    {
        private TimeZoneInfo etz;
        private EMA ema;
        private MAX entryHi, exitHi;
        private MIN entryLo, exitLo;
        private double atrR, trR, pdmR, mdmR, adxR;
        private int seeded;
        private double longStop, shortStop;
        private int lastSignalBar = -1000000, tradesThisSession, lastSessionYmd;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "MasterTrendFinderV4";
                Description = "Port of TradingView MASTER TREND FINDER. Research only.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = false;
                ExitOnSessionCloseSeconds = 30;
                BarsRequiredToTrade = 60;
                IsInstantiatedOnEachOptimizationIteration = true;
                EntryLength = 55; ExitLength = 20; EmaLength = 200; RequireFresh = 1;
                UseAdx = 1; DiLength = 14; AdxSmoothing = 14; AdxMin = 20;
                AtrLength = 14; AtrMult = 3.0;
                StartHm = 930; EndHm = 1500; MaxTradesPerSession = 8;
                UseCooldown = 1; CooldownBars = 5;
                Direction = 0; ExitOnClose = 0; MaxBars = 0; FlatHm = 0;
                BlackoutSet = 0; Block1Start = 0; Block1End = 0; Block2Start = 0; Block2End = 0; Block3Start = 0; Block3End = 0;
                TradeFromYmd = 0; TradeToYmd = 0;
            }
            else if (State == State.Configure)
            {
                IsExitOnSessionCloseStrategy = ExitOnClose == 1;
            }
            else if (State == State.DataLoaded)
            {
                try { etz = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); }
                catch { etz = TimeZoneInfo.Local; }
                ema = EMA(Close, EmaLength);
                entryHi = MAX(High, EntryLength); entryLo = MIN(Low, EntryLength);
                exitHi = MAX(High, ExitLength); exitLo = MIN(Low, ExitLength);
            }
        }

        private bool InBlackout(int hm)
        {
            int a1 = Block1Start, b1 = Block1End, a2 = Block2Start, b2 = Block2End, a3 = Block3Start, b3 = Block3End;
            switch (BlackoutSet)
            {
                case 1: a1 = 1000; b1 = 1030; a2 = 1130; b2 = 1300; a3 = 0; b3 = 0; break;
                case 2: a1 = 1000; b1 = 1030; a2 = 1130; b2 = 1300; a3 = 1330; b3 = 1400; break;
                case 3: a1 = 1000; b1 = 1030; a2 = 0; b2 = 0; a3 = 0; b3 = 0; break;
                case 4: a1 = 1130; b1 = 1300; a2 = 0; b2 = 0; a3 = 0; b3 = 0; break;
                case 5: a1 = 1000; b1 = 1015; a2 = 1130; b2 = 1300; a3 = 0; b3 = 0; break;
                case 6: a1 = 1000; b1 = 1045; a2 = 1130; b2 = 1300; a3 = 0; b3 = 0; break;
                case 7: a1 = 1000; b1 = 1030; a2 = 1200; b2 = 1300; a3 = 0; b3 = 0; break;
            }
            return (b1 > a1 && hm >= a1 && hm < b1) || (b2 > a2 && hm >= a2 && hm < b2) || (b3 > a3 && hm >= a3 && hm < b3);
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etz);
        }

        private static double Rma(double prev, double x, int len, bool first)
        {
            return first ? x : (prev * (len - 1) + x) / len;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0) return;

            // Wilder ATR and DMI/ADX (Pine ta.atr / ta.dmi)
            double tr = CurrentBar == 0 ? High[0] - Low[0]
                : Math.Max(High[0] - Low[0], Math.Max(Math.Abs(High[0] - Close[1]), Math.Abs(Low[0] - Close[1])));
            bool first = CurrentBar == 0;
            atrR = Rma(atrR, tr, AtrLength, first);
            if (CurrentBar >= 1)
            {
                double up = High[0] - High[1], dn = Low[1] - Low[0];
                double pdm = up > dn && up > 0 ? up : 0;
                double mdm = dn > up && dn > 0 ? dn : 0;
                bool f2 = CurrentBar == 1;
                trR = Rma(trR, tr, DiLength, f2);
                pdmR = Rma(pdmR, pdm, DiLength, f2);
                mdmR = Rma(mdmR, mdm, DiLength, f2);
            }
            double plusDi = trR > 0 ? 100 * pdmR / trR : 0;
            double minusDi = trR > 0 ? 100 * mdmR / trR : 0;
            double sum = plusDi + minusDi;
            double dx = sum > 0 ? 100 * Math.Abs(plusDi - minusDi) / sum : 0;
            if (CurrentBar >= 1) { adxR = Rma(adxR, dx, AdxSmoothing, seeded == 0); seeded = 1; }

            if (CurrentBar < Math.Max(EntryLength, ExitLength) + 3) return;

            double eHi = entryHi[1], eLo = entryLo[1], eHi1 = entryHi[2], eLo1 = entryLo[2];
            double xHi = exitHi[1], xLo = exitLo[1];
            double atrStop = atrR * AtrMult;

            // ---- flat-by time (V3) ----
            DateTime closeEt = ToEt(Time[0]);
            int closeHm = closeEt.Hour * 100 + closeEt.Minute;
            DateTime cutEt = closeEt.Date.AddHours(FlatHm / 100).AddMinutes(FlatHm % 100 - BarsPeriod.Value);
            int cutHm = cutEt.Hour * 100 + cutEt.Minute;
            bool flatNow = FlatHm > 0 && closeHm >= cutHm && closeHm < 1800;
            if (flatNow && Position.MarketPosition == MarketPosition.Long) { ExitLong("Long Flat Time", "Long"); return; }
            if (flatNow && Position.MarketPosition == MarketPosition.Short) { ExitShort("Short Flat Time", "Short"); return; }

            // ---- manage open position (Pine LONG / SHORT MANAGEMENT) ----
            if (Position.MarketPosition == MarketPosition.Long)
            {
                longStop = Math.Max(longStop, Close[0] - atrStop);
                SetStopLoss("Long", CalculationMode.Price, longStop, false);
                if (Close[0] < xLo) ExitLong("Long Channel Exit", "Long");
                else if (MaxBars > 0 && BarsSinceEntryExecution("Long") >= MaxBars - 1) ExitLong("Long Time Exit", "Long");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                shortStop = Math.Min(shortStop, Close[0] + atrStop);
                SetStopLoss("Short", CalculationMode.Price, shortStop, false);
                if (Close[0] > xHi) ExitShort("Short Channel Exit", "Short");
                else if (MaxBars > 0 && BarsSinceEntryExecution("Short") >= MaxBars - 1) ExitShort("Short Time Exit", "Short");
            }

            // ---- session, counters, cooldown ----
            DateTime openEt = ToEt(Time[0]).AddMinutes(-BarsPeriod.Value);
            int hm = openEt.Hour * 100 + openEt.Minute;
            int ymd = openEt.Year * 10000 + openEt.Month * 100 + openEt.Day;
            bool inSession = hm >= StartHm && hm < EndHm;
            if (inSession && ymd != lastSessionYmd) { tradesThisSession = 0; lastSessionYmd = ymd; }
            bool cooldownOk = UseCooldown == 0 || CooldownBars == 0 || CurrentBar - lastSignalBar >= CooldownBars;

            if (Position.MarketPosition != MarketPosition.Flat) return;
            if (!inSession || tradesThisSession >= MaxTradesPerSession || !cooldownOk) return;
            if (TradeFromYmd > 0 && ymd < TradeFromYmd) return;
            if (TradeToYmd > 0 && ymd >= TradeToYmd) return;
            if (InBlackout(closeHm)) return;

            bool bull = Close[0] > ema[0], bear = Close[0] < ema[0];
            bool longStr = UseAdx == 0 || (adxR >= AdxMin && plusDi > minusDi);
            bool shortStr = UseAdx == 0 || (adxR >= AdxMin && minusDi > plusDi);
            bool longBo = RequireFresh == 1 ? (Close[0] > eHi && Close[1] <= eHi1) : Close[0] > eHi;
            bool shortBo = RequireFresh == 1 ? (Close[0] < eLo && Close[1] >= eLo1) : Close[0] < eLo;

            if (Direction != -1 && bull && longStr && longBo)
            {
                lastSignalBar = CurrentBar; tradesThisSession++;
                longStop = Close[0] - atrStop;
                SetStopLoss("Long", CalculationMode.Price, longStop, false);
                EnterLong(1, "Long");
            }
            else if (Direction != 1 && bear && shortStr && shortBo)
            {
                lastSignalBar = CurrentBar; tradesThisSession++;
                shortStop = Close[0] + atrStop;
                SetStopLoss("Short", CalculationMode.Price, shortStop, false);
                EnterShort(1, "Short");
            }
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Donchian entry length", Order = 1, GroupName = "Trend")]
        public int EntryLength { get; set; }
        [NinjaScriptProperty][Display(Name = "Donchian exit length", Order = 2, GroupName = "Trend")]
        public int ExitLength { get; set; }
        [NinjaScriptProperty][Display(Name = "Regime EMA length", Order = 3, GroupName = "Trend")]
        public int EmaLength { get; set; }
        [NinjaScriptProperty][Display(Name = "Require fresh breakout (1/0)", Order = 4, GroupName = "Trend")]
        public int RequireFresh { get; set; }
        [NinjaScriptProperty][Display(Name = "Use ADX/DMI (1/0)", Order = 1, GroupName = "Strength")]
        public int UseAdx { get; set; }
        [NinjaScriptProperty][Display(Name = "DI length", Order = 2, GroupName = "Strength")]
        public int DiLength { get; set; }
        [NinjaScriptProperty][Display(Name = "ADX smoothing", Order = 3, GroupName = "Strength")]
        public int AdxSmoothing { get; set; }
        [NinjaScriptProperty][Display(Name = "Minimum ADX", Order = 4, GroupName = "Strength")]
        public double AdxMin { get; set; }
        [NinjaScriptProperty][Display(Name = "ATR length", Order = 1, GroupName = "Risk")]
        public int AtrLength { get; set; }
        [NinjaScriptProperty][Display(Name = "ATR stop multiplier", Order = 2, GroupName = "Risk")]
        public double AtrMult { get; set; }
        [NinjaScriptProperty][Display(Name = "Session start (ET hhmm, bar open)", Order = 1, GroupName = "Session")]
        public int StartHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Session end, exclusive (ET hhmm)", Order = 2, GroupName = "Session")]
        public int EndHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Max trades per session", Order = 3, GroupName = "Session")]
        public int MaxTradesPerSession { get; set; }
        [NinjaScriptProperty][Display(Name = "Use cooldown (1/0)", Order = 4, GroupName = "Session")]
        public int UseCooldown { get; set; }
        [NinjaScriptProperty][Display(Name = "Cooldown bars", Order = 5, GroupName = "Session")]
        public int CooldownBars { get; set; }
        [NinjaScriptProperty][Display(Name = "Direction (0 both, 1 long, -1 short)", Order = 6, GroupName = "Session")]
        public int Direction { get; set; }
        [NinjaScriptProperty][Display(Name = "Exit at session close (1/0)", Order = 7, GroupName = "Session")]
        public int ExitOnClose { get; set; }
        [NinjaScriptProperty][Display(Name = "Max bars in trade (0 = off)", Order = 3, GroupName = "Risk")]
        public int MaxBars { get; set; }
        [NinjaScriptProperty][Display(Name = "Flat by (ET hhmm, 0 = off)", Order = 4, GroupName = "Risk")]
        public int FlatHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Blackout preset (0 = use windows)", Order = 1, GroupName = "Blackout")]
        public int BlackoutSet { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 1 start (ET hhmm fill time)", Order = 2, GroupName = "Blackout")]
        public int Block1Start { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 1 end, exclusive", Order = 3, GroupName = "Blackout")]
        public int Block1End { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 2 start", Order = 4, GroupName = "Blackout")]
        public int Block2Start { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 2 end, exclusive", Order = 5, GroupName = "Blackout")]
        public int Block2End { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 3 start", Order = 6, GroupName = "Blackout")]
        public int Block3Start { get; set; }
        [NinjaScriptProperty][Display(Name = "Block 3 end, exclusive", Order = 7, GroupName = "Blackout")]
        public int Block3End { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade from (yyyymmdd, 0 = off)", Order = 1, GroupName = "Window")]
        public int TradeFromYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade to, exclusive (yyyymmdd, 0 = off)", Order = 2, GroupName = "Window")]
        public int TradeToYmd { get; set; }
        #endregion
    }
}
