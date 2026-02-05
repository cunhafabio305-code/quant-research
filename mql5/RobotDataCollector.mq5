//+------------------------------------------------------------------+
//|                                           RobotDataCollector.mq5 |
//|                                  Copyright 2026, Quant Research  |
//+------------------------------------------------------------------+
#property copyright "Gean Machado"
#property version   "1.10"
#property strict

input string FileName = "WIN_M15_Quant_Data.csv";

int fileHandle;
datetime lastDate;

bool IsUSDaylightSaving(datetime time) {
   MqlDateTime dt; TimeToStruct(time, dt);
   if(dt.mon > 3 && dt.mon < 11) return true;
   if(dt.mon == 3 && (dt.day - dt.day_of_week >= 8)) return true;
   if(dt.mon == 11 && (dt.day - dt.day_of_week <= 0)) return true;
   return false;
}

int OnInit() {
   fileHandle = FileOpen(FileName, FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON, ',');
   if(fileHandle == INVALID_HANDLE) return(INIT_FAILED);

   FileWrite(fileHandle, 
      "Timestamp", "Open", "High", "Low", "Close", "TickVolume", "RealVolume",
      "BodySize", "UpperWick", "LowerWick", "CandleRange",
      "IsB3Open", "IsUSOpen", "Hour", "Min", "Day",
      "MFE_InBar", "MAE_InBar"
   );
   return(INIT_SUCCEEDED);
}

void OnTick() {
   MqlRates rates[];
   ArraySetAsSeries(rates, true);
   if(CopyRates(_Symbol, _Period, 1, 1, rates) < 1) return;

   if(rates[0].time == lastDate) return; 
   lastDate = rates[0].time;

   MqlDateTime dt; TimeToStruct(rates[0].time, dt);
   bool isUSDST = IsUSDaylightSaving(rates[0].time);
   int usOpenHour = isUSDST ? 10 : 11;
   bool isUSOpen = (dt.hour > usOpenHour) || (dt.hour == usOpenHour && dt.min >= 30);
   
   double body = MathAbs(rates[0].close - rates[0].open);
   double range = rates[0].high - rates[0].low;
   double upperWick = rates[0].high - MathMax(rates[0].open, rates[0].close);
   double lowerWick = MathMin(rates[0].open, rates[0].close) - rates[0].low;
   double mfe = (rates[0].close > rates[0].open) ? (rates[0].high - rates[0].open) : (rates[0].open - rates[0].low);
   double mae = (rates[0].close > rates[0].open) ? (rates[0].open - rates[0].low) : (rates[0].high - rates[0].open);

   FileWrite(fileHandle, 
      TimeToString(rates[0].time), rates[0].open, rates[0].high, rates[0].low, rates[0].close, rates[0].tick_volume, rates[0].real_volume,
      body, upperWick, lowerWick, range,
      (dt.hour >= 10), isUSOpen, dt.hour, dt.min, dt.day_of_week,
      mfe, mae
   );
}

void OnDeinit(const int reason) { FileClose(fileHandle); }
