#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// Research only. Linda Raschke "Anti" on her 3-10 oscillator (MACD 3/10/16, simple averages).
// Short setup (long is the mirror):
//   1) Shock: the 3-10 line makes a new countertrend low (lowest of Lookback bars, below zero),
//      optionally after an up-trend (signal line above zero within PriorBars).
//   2) The 16-bar signal line slopes down (direction of the new trend).
//   3) Pullback: the 3-10 line turns up toward the signal line while the signal keeps falling.
//   Trigger: the 3-10 line hooks back down. Enter at bar close, stop above the pullback high,
//   target TargetR x risk, optional breakeven, time exit 15:45 ET.
namespace NinjaTrader.NinjaScript.Strategies
{
    public class MacdAntiV1 : Strategy
    {
        private TimeZoneInfo etz;
        private Series<double> osc;
        private SMA fast, slow, sig;
        private int dir;              // armed direction: +1 long setup, -1 short setup, 0 none
        private bool pulling, touched;
        private int pbBars, tradesToday;
        private double pbExt, ePx, eRisk;
        private bool beDone;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "MacdAntiV1";
                Description = "Raschke 'Anti' on the 3-10 oscillator. Research only.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                BarsRequiredToTrade = 40;
                IsInstantiatedOnEachOptimizationIteration = true;
                FastLen = 3; SlowLen = 10; SigLen = 16;
                Lookback = 20; RequirePriorTrend = 1; PriorBars = 40;
                RequireTouch = 0; ExpiryBars = 10;
                TargetR = 2.0; BeR = 0; MaxRiskPts = 0;
                MaxTradesPerDay = 2; StartHm = 945; LastEntryHm = 1500; ExitHm = 1545;
                TradeFromYmd = 0; TradeToYmd = 0;
            }
            else if (State == State.DataLoaded)
            {
                try { etz = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); }
                catch { etz = TimeZoneInfo.Local; }
                osc = new Series<double>(this);
                fast = SMA(Close, FastLen);
                slow = SMA(Close, SlowLen);
                sig = SMA(osc, SigLen);
            }
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etz);
        }

        private void Disarm() { dir = 0; pulling = false; touched = false; pbBars = 0; }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0) return;
            osc[0] = fast[0] - slow[0];
            if (CurrentBar < Math.Max(Lookback, PriorBars) + SigLen + 2) return;

            DateTime closeEt = ToEt(Time[0]);
            DateTime startEt = closeEt.AddMinutes(-BarsPeriod.Value);
            int hm = startEt.Hour * 100 + startEt.Minute;
            if (Bars.IsFirstBarOfSession) tradesToday = 0;

            double m = osc[0], m1 = osc[1], s = sig[0], s1 = sig[1];
            bool sigDn = s < s1, sigUp = s > s1;

            // breakeven
            if (BeR > 0 && !beDone)
            {
                if (Position.MarketPosition == MarketPosition.Long && High[0] >= ePx + BeR * eRisk)
                { SetStopLoss("L", CalculationMode.Price, ePx, false); beDone = true; }
                else if (Position.MarketPosition == MarketPosition.Short && Low[0] <= ePx - BeR * eRisk)
                { SetStopLoss("S", CalculationMode.Price, ePx, false); beDone = true; }
            }
            if (hm >= ExitHm && Position.MarketPosition != MarketPosition.Flat)
            {
                if (Position.MarketPosition == MarketPosition.Long) ExitLong("time", "L");
                else ExitShort("time", "S");
            }

            // 1) shock: new countertrend momentum extreme
            double lo = MIN(osc, Lookback)[0], hi = MAX(osc, Lookback)[0];
            bool newLow = m <= lo && m < 0 && (RequirePriorTrend == 0 || MAX(sig, PriorBars)[0] > 0);
            bool newHigh = m >= hi && m > 0 && (RequirePriorTrend == 0 || MIN(sig, PriorBars)[0] < 0);
            if (newLow) { dir = -1; pulling = false; touched = false; pbBars = 0; pbExt = High[0]; }
            else if (newHigh) { dir = 1; pulling = false; touched = false; pbBars = 0; pbExt = Low[0]; }
            else if (dir != 0)
            {
                // 2) signal must keep sloping with the new trend
                if ((dir == -1 && !sigDn) || (dir == 1 && !sigUp)) { Disarm(); }
                else
                {
                    pbExt = dir == -1 ? Math.Max(pbExt, High[0]) : Math.Min(pbExt, Low[0]);
                    // 3) pullback toward the signal line
                    if (!pulling && ((dir == -1 && m > m1) || (dir == 1 && m < m1))) pulling = true;
                    if (pulling)
                    {
                        pbBars++;
                        if ((dir == -1 && m >= s) || (dir == 1 && m <= s)) touched = true;
                        if (pbBars > ExpiryBars) Disarm();
                    }
                }
            }

            int ymd = closeEt.Year * 10000 + closeEt.Month * 100 + closeEt.Day;
            if (TradeFromYmd > 0 && ymd < TradeFromYmd) return;
            if (TradeToYmd > 0 && ymd >= TradeToYmd) return;
            if (dir == 0 || !pulling || pbBars < 2) return;
            if (Position.MarketPosition != MarketPosition.Flat) return;
            if (hm < StartHm || hm > LastEntryHm || tradesToday >= MaxTradesPerDay) return;
            if (RequireTouch == 1 && !touched) return;

            // trigger: oscillator hooks back in the new-trend direction
            bool hookDn = dir == -1 && m < m1 && sigDn;
            bool hookUp = dir == 1 && m > m1 && sigUp;
            if (!hookDn && !hookUp) return;

            double tick = TickSize;
            if (hookDn)
            {
                double stop = pbExt + tick;
                eRisk = stop - Close[0];
                if (eRisk <= tick || (MaxRiskPts > 0 && eRisk > MaxRiskPts)) { Disarm(); return; }
                ePx = Close[0]; beDone = false;
                SetStopLoss("S", CalculationMode.Price, stop, false);
                SetProfitTarget("S", CalculationMode.Price, Close[0] - TargetR * eRisk);
                EnterShort(1, "S");
            }
            else
            {
                double stop = pbExt - tick;
                eRisk = Close[0] - stop;
                if (eRisk <= tick || (MaxRiskPts > 0 && eRisk > MaxRiskPts)) { Disarm(); return; }
                ePx = Close[0]; beDone = false;
                SetStopLoss("L", CalculationMode.Price, stop, false);
                SetProfitTarget("L", CalculationMode.Price, Close[0] + TargetR * eRisk);
                EnterLong(1, "L");
            }
            tradesToday++;
            Disarm();
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Fast SMA", Order = 1, GroupName = "3-10 oscillator")]
        public int FastLen { get; set; }
        [NinjaScriptProperty][Display(Name = "Slow SMA", Order = 2, GroupName = "3-10 oscillator")]
        public int SlowLen { get; set; }
        [NinjaScriptProperty][Display(Name = "Signal SMA", Order = 3, GroupName = "3-10 oscillator")]
        public int SigLen { get; set; }
        [NinjaScriptProperty][Display(Name = "Shock lookback (bars)", Order = 1, GroupName = "Anti")]
        public int Lookback { get; set; }
        [NinjaScriptProperty][Display(Name = "Require prior trend (1/0)", Order = 2, GroupName = "Anti")]
        public int RequirePriorTrend { get; set; }
        [NinjaScriptProperty][Display(Name = "Prior trend window (bars)", Order = 3, GroupName = "Anti")]
        public int PriorBars { get; set; }
        [NinjaScriptProperty][Display(Name = "Pullback must touch signal (1/0)", Order = 4, GroupName = "Anti")]
        public int RequireTouch { get; set; }
        [NinjaScriptProperty][Display(Name = "Pullback expiry (bars)", Order = 5, GroupName = "Anti")]
        public int ExpiryBars { get; set; }
        [NinjaScriptProperty][Display(Name = "Target (R)", Order = 1, GroupName = "Risk")]
        public double TargetR { get; set; }
        [NinjaScriptProperty][Display(Name = "Breakeven at R (0 off)", Order = 2, GroupName = "Risk")]
        public double BeR { get; set; }
        [NinjaScriptProperty][Display(Name = "Max risk points (0 off)", Order = 3, GroupName = "Risk")]
        public double MaxRiskPts { get; set; }
        [NinjaScriptProperty][Display(Name = "Max trades per day", Order = 4, GroupName = "Risk")]
        public int MaxTradesPerDay { get; set; }
        [NinjaScriptProperty][Display(Name = "First entry (ET hhmm)", Order = 1, GroupName = "Session")]
        public int StartHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Last entry (ET hhmm)", Order = 2, GroupName = "Session")]
        public int LastEntryHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Time exit (ET hhmm)", Order = 3, GroupName = "Session")]
        public int ExitHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade from (yyyymmdd, 0 = off)", Order = 1, GroupName = "Window")]
        public int TradeFromYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade to, exclusive (yyyymmdd, 0 = off)", Order = 2, GroupName = "Window")]
        public int TradeToYmd { get; set; }
        #endregion
    }
}
