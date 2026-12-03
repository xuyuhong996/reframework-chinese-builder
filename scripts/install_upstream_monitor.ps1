param(
    [string]$Proxy = '',
    [string]$StateDirectory = (Join-Path $env:LOCALAPPDATA 'REFrameworkSync')
)

$ErrorActionPreference = 'Stop'
$taskName = 'REFramework-Upstream-Fallback'
$repository = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$entry = Join-Path $PSScriptRoot 'upstream_monitor.py'
$python = (Get-Command python.exe -ErrorAction Stop).Source
$pythonWindowless = Join-Path (Split-Path $python) 'pythonw.exe'
if (-not (Test-Path -LiteralPath $pythonWindowless -PathType Leaf)) {
    throw '未找到 pythonw.exe，请先安装当前用户使用的 Python。'
}

$arguments = '-I "{0}" --repository-dir "{1}" --state-dir "{2}"' -f $entry, $repository, $StateDirectory
if ($Proxy) {
    $proxyUri = [Uri]$Proxy
    if ($proxyUri.Scheme -notin @('http', 'https') -or -not $proxyUri.IsAbsoluteUri) {
        throw '代理必须是有效的 HTTP 或 HTTPS 地址。'
    }
    $arguments += ' --proxy "{0}"' -f $proxyUri.AbsoluteUri
}

$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and -not $existing.Actions[0].Arguments.Contains(('"{0}"' -f $entry))) {
    throw '存在同名但来源不同的计划任务，已保留原任务。'
}

$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute $pythonWindowless -Argument $arguments -WorkingDirectory $repository
$timer = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 30)
$login = New-ScheduledTaskTrigger -AtLogOn -User $identity
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 5) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive -RunLevel Limited

# 凭据仍由当前用户的 Git 登录管理，不保存密码；Python 无窗口运行。
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($timer, $login) `
    -Settings $settings -Principal $principal -Force `
    -Description '每30分钟及登录时检查官方、汉化和N网同步；仅在当前用户已登录且联网时运行。' | Out-Null
Write-Output "已安装本机兜底检查：$taskName"
Write-Output "检查记录：$StateDirectory"
