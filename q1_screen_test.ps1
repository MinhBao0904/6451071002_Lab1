Set-Location 'D:\Downloads\6451071002_Lab1'
$Host.UI.RawUI.WindowTitle = 'LAB1 Q1 - Run result'
Write-Host 'SOURCE: import pandas as pd; d = pd.read_csv("data/titanic.csv"); print(d.shape); print(d.info())' -ForegroundColor Cyan
python -c "import pandas as pd; d=pd.read_csv('data/titanic.csv'); print('Shape:',d.shape); print(d.info())"
Read-Host 'Screenshot check - press Enter to close'
