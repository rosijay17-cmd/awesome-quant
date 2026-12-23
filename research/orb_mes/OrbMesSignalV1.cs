#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

// OrbMesSignalV1 (2026-12-23, requested by Jay: "Yes, please, absolutely"): SIGNAL-ONLY version of ORB C.
// This is an INDICATOR. It cannot place, change or cancel orders. Jay presses the button himself
// (the Apex performance account does not allow automated strategies).
// The signal logic is copied line for line from OrbMesLiveV4 (frozen settings, FROZEN_SETTINGS_2026-12-21.md):
// ORB 09:30-09:55 ET, width 0.15-0.80%, daily close vs 20-day EMA (RTH daily bars) picks the side,
// close beyond the OR AND beyond the previous RTH day high/low AND efficiency ratio >= 0.30,
// entry window 10:00-11:55 ET bar starts, one signal per day, stop = OR mid, target = 2R,
// breakeven after a bar closes at 1R, time exit at the 15:45 bar.
// It alerts (sound + Alerts window, real time only) on: ENTRY, MOVE STOP TO BREAKEVEN, STOP / TARGET hit, TIME EXIT.
// Optional: also sends each alert through a NinjaTrader Share service (email / text) if ShareService is set.
namespace NinjaTrader.NinjaScript.Indicators
{
    public class OrbMesSignalV1 : Indicator
    {
        private const double ErMin = 0.30;
        private const double BeR = 1.0;
        private const double WMin = 0.15;
        private const double WMax = 0.80;

        private TimeZoneInfo etz;
        private double orH, orL, widthPct, sOpen, path, pdh, pdl, rthH, rthL;
        private bool orReady, signalled, haveRth;
        // virtual trade, used only to tell Jay what to do next
        private int side;            // 1 long, -1 short, 0 none
        private double ePx, eRisk, stopPx, tgtPx;
        private bool beDone;
        private int entryBar;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "OrbMesSignalV1";
                Description = "ORB C signal-only alerts (no orders). Same rules as OrbMesLiveV4.";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                DisplayInDataBox = false;
                PaintPriceMarkers = false;
                IsSuspendedWhileInactive = false;
                Contracts = 1;
                SoundFile = "Alert2.wav";
                ShareService = "";
            }
            else if (State == State.Configure)
            {
                AddDataSeries(null, new BarsPeriod { BarsPeriodType = BarsPeriodType.Day, Value = 1 }, 300, "CME US Index Futures RTH", null);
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

        private void Notify(string id, string msg, Priority prio)
        {
            Print("OrbMesSignalV1 " + Time[0].ToString("yyyy-MM-dd HH:mm") + " " + msg);
            if (State != State.Realtime) return;   // no alert spam while loading history
            string full = Instrument.FullName + " ORB C: " + msg;
            Alert(id + Time[0].Ticks, prio, full, Core.Globals.InstallDir + @"sounds\" + SoundFile, 0, Brushes.Yellow, Brushes.Black);
            if (!string.IsNullOrWhiteSpace(ShareService))
            {
                try { Share(ShareService, full); }
                catch (Exception ex) { Print("OrbMesSignalV1 share failed: " + ex.Message); }
            }
        }

        private string P(double x) { return Instrument.MasterInstrument.FormatPrice(x); }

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
                orReady = false; signalled = false; sOpen = double.NaN; path = 0;
                rthH = double.MinValue; rthL = double.MaxValue;
                side = 0;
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
                Draw.HorizontalLine(this, "orbH", orH, Brushes.SteelBlue);
                Draw.HorizontalLine(this, "orbL", orL, Brushes.SteelBlue);
            }

            // manage the virtual trade (bars after the entry bar)
            if (side != 0 && CurrentBar > entryBar)
            {
                bool stopHit = side > 0 ? Low[0] <= stopPx : High[0] >= stopPx;
                bool tgtHit = side > 0 ? High[0] >= tgtPx : Low[0] <= tgtPx;
                if (stopHit)
                {
                    Notify("orbStop", (beDone ? "BREAKEVEN STOP hit at " : "STOP hit at ") + P(stopPx) + ". Trade over. Done for the day.", Priority.High);
                    side = 0;
                }
                else if (tgtHit)
                {
                    Notify("orbTgt", "TARGET hit at " + P(tgtPx) + ". Trade over. Done for the day.", Priority.High);
                    side = 0;
                }
                else if (hm == 1545)
                {
                    Notify("orbTime", "TIME EXIT: close the position at market now (15:45 ET rule).", Priority.High);
                    side = 0;
                }
                else if (!beDone && (side > 0 ? High[0] >= ePx + BeR * eRisk : Low[0] <= ePx - BeR * eRisk))
                {
                    beDone = true; stopPx = ePx;
                    Draw.HorizontalLine(this, "orbStopLn", stopPx, Brushes.Orange);
                    Notify("orbBe", "1R reached: MOVE STOP TO BREAKEVEN at " + P(ePx) + ".", Priority.High);
                }
            }

            if (!orReady || signalled) return;
            bool inWin = hm >= 1000 && hm <= 1155;
            bool widthOk = widthPct >= WMin && widthPct <= WMax;
            if (!inWin || !widthOk) return;

            double dC = Closes[1][0];
            double dE = EMA(BarsArray[1], 20)[0];
            bool longOK = dC > dE;
            bool shortOK = dC < dE;
            bool longSig = Close[0] > orH && Close[0] > pdh;
            bool shortSig = Close[0] < orL && Close[0] < pdl;
            bool erOk = er >= ErMin;

            bool goL = longOK && longSig && erOk;
            bool goS = !goL && shortOK && shortSig && erOk;
            if (!goL && !goS) return;

            double mid = (orH + orL) / 2;
            side = goL ? 1 : -1;
            ePx = Close[0];
            eRisk = goL ? Close[0] - mid : mid - Close[0];
            stopPx = mid;
            tgtPx = goL ? Close[0] + 2 * eRisk : Close[0] - 2 * eRisk;
            beDone = false; entryBar = CurrentBar; signalled = true;

            string tag = "orbSig" + closeEt.ToString("yyyyMMdd");
            if (goL) Draw.ArrowUp(this, tag, true, 0, Low[0] - 2 * TickSize, Brushes.LimeGreen);
            else Draw.ArrowDown(this, tag, true, 0, High[0] + 2 * TickSize, Brushes.Red);
            Draw.Text(this, tag + "t", (goL ? "BUY " : "SELL ") + Contracts + "  E " + P(ePx) + "  S " + P(stopPx) + "  T " + P(tgtPx),
                0, goL ? Low[0] - 8 * TickSize : High[0] + 8 * TickSize);
            Draw.HorizontalLine(this, "orbStopLn", stopPx, Brushes.Red);
            Draw.HorizontalLine(this, "orbTgtLn", tgtPx, Brushes.LimeGreen);

            double riskUsd = eRisk * Instrument.MasterInstrument.PointValue * Contracts;
            Notify("orbEntry", string.Format("{0} {1} now. Entry ~{2}, STOP {3} (OR mid), TARGET {4} (2R). Risk about ${5:F0}. Bracket on, then hands off.",
                goL ? "BUY" : "SELL", Contracts, P(ePx), P(stopPx), P(tgtPx), riskUsd), Priority.High);
        }

        #region Properties
        [NinjaScriptProperty][Range(1, 10)]
        [Display(Name = "Contracts (for the alert text and risk $)", Order = 1, GroupName = "Alerts")]
        public int Contracts { get; set; }
        [NinjaScriptProperty]
        [Display(Name = "Sound file (in NinjaTrader sounds folder)", Order = 2, GroupName = "Alerts")]
        public string SoundFile { get; set; }
        [NinjaScriptProperty]
        [Display(Name = "Share service name for email/text (blank = off)", Order = 3, GroupName = "Alerts")]
        public string ShareService { get; set; }
        #endregion
    }
}
