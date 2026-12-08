$ErrorActionPreference = 'Continue'
Set-Location 'C:\Users\tukum\Downloads\viet-stonk'

function Run-Step {
    param([string]$Label, [string]$LogPath, [scriptblock]$Cmd)
    Write-Host "=== START $Label $(Get-Date -Format o) ==="
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    & $Cmd 2>&1 | Tee-Object -FilePath $LogPath
    $code = $LASTEXITCODE
    $sw.Stop()
    Write-Host "=== END $Label exit=$code elapsed_sec=$([math]::Round($sw.Elapsed.TotalSeconds,1)) $(Get-Date -Format o) ==="
    return $code
}

$codes = @()

$codes += Run-Step -Label 'trial_ssi' -LogPath '_vnact/trial_ssi.log' -Cmd {
    vnq trial --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost ssi --params '{"top_n":50,"n_hold":20}'
}

$codes += Run-Step -Label 'trial_tcbs' -LogPath '_vnact/trial_tcbs.log' -Cmd {
    vnq trial --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost tcbs --params '{"top_n":50,"n_hold":20}'
}

$codes += Run-Step -Label 'research_grid_tcbs' -LogPath '_vnact/research_grid_tcbs.log' -Cmd {
    vnq agents research --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost tcbs --grid '{"top_n":[50],"n_hold":[10,20],"weighting":["equal","inverse_vol"]}'
}

Write-Host "ALL_CODES=$($codes -join ',')"
