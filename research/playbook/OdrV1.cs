#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// OdrV1 (2026-12-21): BACKTEST-ONLY research strategy for the playbook setup "ODR - Opening-Drive Retrace
// Rejection" (research/playbook/ODR_opening_drive_retrace.md), built from Jay's manual MNQ short of 2026-12-21.
// It never trades in real time: every real-time bar is ignored, on every account.
//
// Rules (down drive shown; up drive is the mirror):
//  1. Drive: from the 09:30 ET bar, L = lowest low so far, H = highest high from 09:30 up to L's bar.
//     Drive size (H-L)/H*100 >= DriveMinPct, and L must be set by DriveEndHm (bar start).
//  2. Retrace: RH = highest high after L's bar. Retrace fraction f = (RH-L)/(H-L).
//     Setup is armed once f >= MinRetraceFib. It dies for the day if price trades at/above the stop level.
//  3. Signal bar (bar start between WinStartHm and WinEndHm): high < RH (lower high), close < open (red),
//     and (if UseSma) close < 15-min SMA(SmaPeriod) and that SMA is falling.
//  4. Entry: sell stop 1 tick under the signal bar low, live for the next bar only.
//  5. Stop: L + StopFib*(H-L) + StopBufTicks ticks. Target: L + TgtBufTicks ticks.
//     Skip if (entry-target)/(stop-entry) < MinRR. One trade per day. Optional breakeven at BeR R.
//  6. Time exit at the 15:45 ET bar; exit on session close as backstop.
namespace NinjaTrader.NinjaScript.Strategies
{
    public class OdrV1 : Strategy
    {
        private const int Qty = 1;
        private TimeZoneInfo etz;

        private bool started, traded, deadDn, deadUp, beDone;
        private double hi, lo, dnH, dnL, upL, upH, rhDn, rlUp;
        private int dnLBar, upHBar, rhDnBar, rlUpBar;
        private double ePx, eRisk;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "OdrV1";
                Description = "BACKTEST ONLY. Opening-drive retrace rejection (ODR playbook draft). No real-time orders.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                DriveMinPct = 0.8;
                DriveEndHm = 1030;
                MinRetraceFib = 0.5;
                StopFib = 0.618;
                StopBufTicks = 8;
                TgtBufTicks = 7;
                MinRR = 1.8;
                WinStartHm = 1015;
                WinEndHm = 1155;
                UseSma = 1;
                SmaPeriod = 14;
                BeR = 0;
                AllowLong = 1;
                AllowShort = 1;
                TradeFromYmd = 0; TradeToYmd = 0;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Minute, 15);
            }
            else if (State == State.DataLoaded)
            {
                try { etz = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); }
                catch { etz = TimeZoneInfo.Local; }
            }
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etz);
        }

        protected override void OnBarUpdate()
        {
            if (State == State.Realtime) return;          // backtest only, on every account
            if (BarsInProgress != 0) return;
            if (CurrentBars[0] < 2 || CurrentBars[1] < SmaPeriod + 2) return;

            DateTime closeEt = ToEt(Time[0]);
            DateTime startEt = closeEt.AddMinutes(-BarsPeriod.Value);
            int hm = startEt.Hour * 100 + startEt.Minute;
            int ymd = closeEt.Year * 10000 + closeEt.Month * 100 + closeEt.Day;

            if (Bars.IsFirstBarOfSession)
            {
                started = false; traded = false; deadDn = false; deadUp = false;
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

            if (hm < 930 || hm >= 1600) return;

            // ---- drive bookkeeping (uses this bar's range) ----
            if (!started)
            {
                started = true;
                hi = High[0]; lo = Low[0];
                dnH = High[0]; dnL = Low[0]; dnLBar = CurrentBar;
                upL = Low[0]; upH = High[0]; upHBar = CurrentBar;
                rhDn = double.NaN; rlUp = double.NaN;
            }
            else
            {
                if (High[0] > hi) hi = High[0];
                if (Low[0] < lo) lo = Low[0];
                // a new low (before DriveEndHm) resets the down drive leg and its retrace
                if (hm <= DriveEndHm && Low[0] < dnL) { dnL = Low[0]; dnH = Math.Max(dnH, hi); dnLBar = CurrentBar; rhDn = double.NaN; deadDn = false; }
                if (hm <= DriveEndHm && High[0] > upH) { upH = High[0]; upL = Math.Min(upL, lo); upHBar = CurrentBar; rlUp = double.NaN; deadUp = false; }
            }
            // dnH must be the high BEFORE the low: hi at the time the low was set (tracked above via Math.Max(dnH, hi)).

            double tick = TickSize;
            bool inWin = hm >= WinStartHm && hm <= WinEndHm;
            bool dayOk = !(TradeFromYmd > 0 && ymd < TradeFromYmd) && !(TradeToYmd > 0 && ymd >= TradeToYmd);

            // ---- short setup after a down drive ----
            double dnSize = dnH - dnL;
            bool dnDrive = dnSize > 0 && dnSize / dnH * 100 >= DriveMinPct;
            if (dnDrive && CurrentBar > dnLBar && !deadDn)
            {
                double stopPx = Instrument.MasterInstrument.RoundToTickSize(dnL + StopFib * dnSize + StopBufTicks * tick);
                if (High[0] >= stopPx) deadDn = true;                       // retrace went too far: setup dead
                else
                {
                    double prevRh = rhDn;
                    if (double.IsNaN(rhDn) || High[0] > rhDn) { rhDn = High[0]; rhDnBar = CurrentBar; }
                    double f = (rhDn - dnL) / dnSize;
                    bool lowerHigh = !double.IsNaN(prevRh) && CurrentBar > rhDnBar && High[0] < rhDn;
                    bool red = Close[0] < Open[0];
                    bool smaOk = UseSma == 0 || (Close[0] < SMA(BarsArray[1], SmaPeriod)[0] && SMA(BarsArray[1], SmaPeriod)[0] < SMA(BarsArray[1], SmaPeriod)[1]);
                    double entry = Low[0] - tick;
                    double target = dnL + TgtBufTicks * tick;
                    double risk = stopPx - entry, reward = entry - target;
                    if (AllowShort == 1 && dayOk && inWin && !traded && Position.MarketPosition == MarketPosition.Flat
                        && f >= MinRetraceFib && lowerHigh && red && smaOk && risk > 0 && reward / risk >= MinRR)
                    {
                        ePx = entry; eRisk = risk; beDone = false;
                        SetStopLoss("S", CalculationMode.Price, stopPx, false);
                        SetProfitTarget("S", CalculationMode.Price, target);
                        EnterShortStopMarket(Qty, entry, "S");               // live for the next bar only
                        return;
                    }
                }
            }

            // ---- long setup after an up drive (mirror) ----
            double upSize = upH - upL;
            bool upDrive = upSize > 0 && upSize / upL * 100 >= DriveMinPct;
            if (upDrive && CurrentBar > upHBar && !deadUp)
            {
                double stopPx = Instrument.MasterInstrument.RoundToTickSize(upH - StopFib * upSize - StopBufTicks * tick);
                if (Low[0] <= stopPx) deadUp = true;
                else
                {
                    double prevRl = rlUp;
                    if (double.IsNaN(rlUp) || Low[0] < rlUp) { rlUp = Low[0]; rlUpBar = CurrentBar; }
                    double f = (upH - rlUp) / upSize;
                    bool higherLow = !double.IsNaN(prevRl) && CurrentBar > rlUpBar && Low[0] > rlUp;
                    bool green = Close[0] > Open[0];
                    bool smaOk = UseSma == 0 || (Close[0] > SMA(BarsArray[1], SmaPeriod)[0] && SMA(BarsArray[1], SmaPeriod)[0] > SMA(BarsArray[1], SmaPeriod)[1]);
                    double entry = High[0] + tick;
                    double target = upH - TgtBufTicks * tick;
                    double risk = entry - stopPx, reward = target - entry;
                    if (AllowLong == 1 && dayOk && inWin && !traded && Position.MarketPosition == MarketPosition.Flat
                        && f >= MinRetraceFib && higherLow && green && smaOk && risk > 0 && reward / risk >= MinRR)
                    {
                        ePx = entry; eRisk = risk; beDone = false;
                        SetStopLoss("L", CalculationMode.Price, stopPx, false);
                        SetProfitTarget("L", CalculationMode.Price, target);
                        EnterLongStopMarket(Qty, entry, "L");
                    }
                }
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order != null && (execution.Order.Name == "S" || execution.Order.Name == "L")
                && execution.Order.OrderState == OrderState.Filled)
                traded = true;                                              // one trade per day
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Drive min % of price", Order = 1, GroupName = "Drive")]
        public double DriveMinPct { get; set; }
        [NinjaScriptProperty][Display(Name = "Drive extreme by (HHmm bar start)", Order = 2, GroupName = "Drive")]
        public int DriveEndHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Min retrace fraction", Order = 3, GroupName = "Drive")]
        public double MinRetraceFib { get; set; }
        [NinjaScriptProperty][Display(Name = "Stop fraction", Order = 1, GroupName = "Exits")]
        public double StopFib { get; set; }
        [NinjaScriptProperty][Display(Name = "Stop buffer ticks", Order = 2, GroupName = "Exits")]
        public int StopBufTicks { get; set; }
        [NinjaScriptProperty][Display(Name = "Target buffer ticks (in front of extreme)", Order = 3, GroupName = "Exits")]
        public int TgtBufTicks { get; set; }
        [NinjaScriptProperty][Display(Name = "Min reward/risk", Order = 4, GroupName = "Exits")]
        public double MinRR { get; set; }
        [NinjaScriptProperty][Display(Name = "Breakeven at R (0 = off)", Order = 5, GroupName = "Exits")]
        public double BeR { get; set; }
        [NinjaScriptProperty][Display(Name = "Window start (HHmm bar start)", Order = 1, GroupName = "Entry")]
        public int WinStartHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Window end (HHmm bar start)", Order = 2, GroupName = "Entry")]
        public int WinEndHm { get; set; }
        [NinjaScriptProperty][Display(Name = "Use 15m SMA filter (1/0)", Order = 3, GroupName = "Entry")]
        public int UseSma { get; set; }
        [NinjaScriptProperty][Display(Name = "15m SMA period", Order = 4, GroupName = "Entry")]
        public int SmaPeriod { get; set; }
        [NinjaScriptProperty][Display(Name = "Allow long (1/0)", Order = 5, GroupName = "Entry")]
        public int AllowLong { get; set; }
        [NinjaScriptProperty][Display(Name = "Allow short (1/0)", Order = 6, GroupName = "Entry")]
        public int AllowShort { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade from (yyyymmdd, 0 = off)", Order = 1, GroupName = "Window")]
        public int TradeFromYmd { get; set; }
        [NinjaScriptProperty][Display(Name = "Trade to, exclusive (yyyymmdd, 0 = off)", Order = 2, GroupName = "Window")]
        public int TradeToYmd { get; set; }
        #endregion
    }
}
