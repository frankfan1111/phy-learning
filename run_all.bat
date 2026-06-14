@echo off
REM Run all verifiable learning project demos (Windows)

echo === Month 1: phy-foundation ===
cd /d %~dp0phy-foundation
if not exist .venv python -m venv .venv
call .venv\Scripts\pip install -r requirements.txt -q
call .venv\Scripts\python week1_ber_simulation.py
call .venv\Scripts\python week2_ofdm_simulation.py
call .venv\Scripts\python week3_qpsk_transceiver.py
call .venv\Scripts\python week4_lte_pss_sss.py

echo === Month 2: nr-downlink-sim ===
cd /d %~dp0nr-downlink-sim
if not exist .venv python -m venv .venv
call .venv\Scripts\pip install -r requirements.txt -q
call .venv\Scripts\python nr_ssb_detection.py
call .venv\Scripts\python nr_downlink_chain.py

echo === Month 3: nr-fixed-phy ===
cd /d %~dp0nr-fixed-phy
gcc -Wall -O2 -std=c11 -Iinclude -o test_fixed_phy.exe src/fft_fixed.c src/eq_fixed.c src/ssb_detect_fixed.c tests/test_fixed_phy.c -lm
test_fixed_phy.exe

echo === Month 4: dl-channel-est ===
cd /d %~dp0dl-channel-est
if not exist .venv python -m venv .venv
call .venv\Scripts\pip install numpy matplotlib torch --extra-index-url https://download.pytorch.org/whl/cpu -q
call .venv\Scripts\python train_cnn_channel_est.py --epochs 5
call .venv\Scripts\python compare_ls_mmse_dl.py

echo === Job scraper ===
cd /d %~dp0tools\job_scraper
if not exist .venv python -m venv .venv
call .venv\Scripts\pip install -r requirements.txt -q
call .venv\Scripts\python scraper.py --keywords "物理层,基带,5G PHY,Modem"

echo === All demos complete ===
