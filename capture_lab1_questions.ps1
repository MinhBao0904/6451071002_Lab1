Set-Location 'D:\Downloads\6451071002_Lab1'
$Host.UI.RawUI.WindowTitle = 'LAB1 question-by-question execution'
try { $Host.UI.RawUI.BufferSize = New-Object System.Management.Automation.Host.Size(180,5000); $Host.UI.RawUI.WindowSize = New-Object System.Management.Automation.Host.Size(180,56) } catch {}
$ids = @('P1Q1','P1Q2','P1Q3','P1Q4','P1Q5','P1Q6','P1Q7','P1Q8','P1Q9','P1Q10','P1Q11','P1Q12','P1Q14','P1Q15','P1Q16','P1Q17','P1Q18','P2Q1','P2Q2','P2Q3','P2Q4','P2Q5','P2Q6','P2Q7','P2Q8','P2Q9','P2Q10','P2Q11','P2Q12','P2Q13','P2Q14','P2Q15','P2Q16','P2Q17','P2Q18')
foreach ($qid in $ids) {
 Clear-Host
 Write-Host "LAB1 EXECUTION AND RESULT — $qid" -ForegroundColor Yellow
 python qrun_specs.py $qid
 Start-Sleep -Milliseconds 700
 $env:LAB1_SCREEN_ID = $qid
 python -c "import os; from PIL import ImageGrab; ImageGrab.grab().save('screenshots/' + os.environ['LAB1_SCREEN_ID'] + '.png')"
 Write-Host "CAPTURED: screenshots/$qid.png" -ForegroundColor Green
}
Read-Host 'All available question runs captured. Press Enter to close'
