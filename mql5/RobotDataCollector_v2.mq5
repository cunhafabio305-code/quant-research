//+------------------------------------------------------------------+
//| RobotDataCollector_v2.mq5                                        |
//| Append-only OHLC collector. Raw broker/server timestamps only.   |
//+------------------------------------------------------------------+
#property copyright "Original repository attribution retained"
#property version   "2.00"
#property strict

input string FileName = "WIN_M15_Quant_Data_v2.csv";
input string TimestampBasis = "BROKER_SERVER_TIME"; // Metadata only; configure downstream timezone.
input bool FlushEveryBar = true;

int fileHandle = INVALID_HANDLE;
datetime lastBarTime = 0;

int OnInit()
{
   fileHandle = FileOpen(FileName, FILE_READ|FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON, ',');
   if(fileHandle == INVALID_HANDLE)
   {
      PrintFormat("Collector: FileOpen failed. Error=%d", GetLastError());
      return INIT_FAILED;
   }

   ulong size = FileSize(fileHandle);
   if(size == 0)
   {
      FileWrite(fileHandle,
         "Timestamp", "TimestampBasis", "Symbol", "Period",
         "Open", "High", "Low", "Close", "TickVolume", "RealVolume", "Spread",
         "BodySize", "UpperWick", "LowerWick", "CandleRange", "DayOfWeek");
      FileFlush(fileHandle);
   }
   FileSeek(fileHandle, 0, SEEK_END);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   MqlRates rates[];
   ArraySetAsSeries(rates, true);
   ResetLastError();
   int copied = CopyRates(_Symbol, _Period, 1, 1, rates);
   if(copied != 1)
   {
      PrintFormat("Collector: CopyRates failed/empty. copied=%d error=%d", copied, GetLastError());
      return;
   }

   datetime barTime = rates[0].time;
   if(barTime <= 0 || barTime == lastBarTime) return;

   double body = MathAbs(rates[0].close - rates[0].open);
   double range = rates[0].high - rates[0].low;
   double upperWick = rates[0].high - MathMax(rates[0].open, rates[0].close);
   double lowerWick = MathMin(rates[0].open, rates[0].close) - rates[0].low;

   ResetLastError();
   uint written = FileWrite(fileHandle,
      TimeToString(barTime, TIME_DATE|TIME_MINUTES|TIME_SECONDS),
      TimestampBasis, _Symbol, EnumToString(_Period),
      DoubleToString(rates[0].open, _Digits),
      DoubleToString(rates[0].high, _Digits),
      DoubleToString(rates[0].low, _Digits),
      DoubleToString(rates[0].close, _Digits),
      (long)rates[0].tick_volume, (long)rates[0].real_volume, (int)rates[0].spread,
      DoubleToString(body, _Digits), DoubleToString(upperWick, _Digits),
      DoubleToString(lowerWick, _Digits), DoubleToString(range, _Digits),
      TimeDayOfWeek(barTime));

   if(written == 0)
   {
      PrintFormat("Collector: FileWrite failed. Error=%d", GetLastError());
      return;
   }

   lastBarTime = barTime;
   if(FlushEveryBar) FileFlush(fileHandle);
}

void OnDeinit(const int reason)
{
   if(fileHandle != INVALID_HANDLE)
   {
      FileFlush(fileHandle);
      FileClose(fileHandle);
      fileHandle = INVALID_HANDLE;
   }
}
