\# UrbanFloodSurrogateModel



\## Research Goal



Build an AI surrogate model for urban pluvial flood forecasting.



Input:

\- Rainfall time series

\- DEM and terrain factors

\- Drainage network response (optional)



Output:

\- Multi-temporal flood depth raster sequence



\## Baseline Models



1\. CNN + LSTM

2\. ConvLSTM

3\. U-Net



\## Proposed Model



To be determined.



\## Dataset Generation



Rainfall

↓

SWMM

↓

Overflow / Drainage Response

↓

LISFLOOD-FP or HEC-RAS 2D

↓

Flood Depth Sequence



\## Evaluation Metrics



\- RMSE

\- MAE

\- IoU

\- F1 Score

\- Peak Depth Error

\- Volume Error



\## Milestones



Phase 1:

Dataset generation



Phase 2:

CNN-LSTM baseline



Phase 3:

ConvLSTM baseline



Phase 4:

Proposed model



Phase 5:

Paper writing

