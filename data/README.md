# Input data / 原始資料

將以下兩個原始文件放在本目錄，保留文件名；不需要人工改欄位、計算收益或解壓 XLSX。

1. `A股历史行情_20140101_20251231_日线.xlsx`：東方財富（AKShare）後復權日收盤價，工作表 `股票_601398_工商银行`、`股票_002371_北方华创`，列 `日期`、`收盘价（元）`。下載說明工作表提供來源和復權口徑。原始行情範圍 2014-01-01 至 2025-12-31。
2. `fivefactor_monthly.csv`：中央財經大學中國資產管理研究中心，中國股票市場月度因子，底層 CSMAR。必要欄位 `trdmn,mkt_rf,smb,hml,umd,rmw,cma,rf`；月份 YYYYMM 或 YYYY-MM；收益率以小數表示（0.01 = 1%）。採流通市值加權因子，而非 `_equal` 欄位。

來源：
- AKShare: https://akshare.akfamily.xyz/data/stock/stock.html
- 中央財經大學因子資料：https://sf.cufe.edu.cn/kydt/kyjg/zgzcglyjzx/xzzq.htm

原始因子文件包含 1994-02 至 2026-01，實證只用 2014-01 至 2025-12。不要以其他更新版本替代後仍聲稱精確復現。原始文件 SHA-256 見 `../expected/input_sha256.txt`。

第三方資料的再分發權限並未核實。公開版本不包含原始資料；請自行從原始來源取得或使用已獲授權的本地文件。`.gitignore` 排除原始資料與重新生成的結果，避免誤提交。這不構成法律或授權判定。
