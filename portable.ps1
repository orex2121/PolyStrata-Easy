param([ValidateSet("install","update","settings","family","model","custom","add-custom")][string]$Mode, [string]$Id)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
Set-Location -LiteralPath $PSScriptRoot
$runtime = Join-Path $PSScriptRoot ".runtime"
$cache = Join-Path $PSScriptRoot ".cache"
$source = Join-Path $PSScriptRoot "PolyStrata"
$python = "$runtime\python\python.exe"
$git = "$runtime\git\cmd\git.exe"
function Unpack($url, $digest, $name, $folder) {
    $archive = Join-Path $cache $name
    if (!(Test-Path -LiteralPath $archive) -or (Get-FileHash -LiteralPath $archive).Hash -ne $digest) {
        Write-Host "Downloading $name ..."
        Invoke-WebRequest -UseBasicParsing $url -OutFile "$archive.part"
        if ((Get-FileHash -LiteralPath "$archive.part").Hash -ne $digest) { throw "Checksum mismatch: $name" }
        Move-Item -LiteralPath "$archive.part" -Destination $archive -Force
    }
    $stage = Join-Path $runtime ([guid]::NewGuid().ToString())
    New-Item -ItemType Directory -Path $stage | Out-Null
    & "$env:SystemRoot\System32\tar.exe" -xf $archive -C $stage
    if ($LASTEXITCODE) { throw "Could not extract $name" }
    $payload = if ($folder -eq 'python') { Join-Path $stage 'python' } else { $stage }
    Move-Item -LiteralPath $payload -Destination "$runtime\$folder"
}
try {
    if (![Environment]::Is64BitOperatingSystem -or $env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { throw 'Windows x64 required.' }
    New-Item -ItemType Directory -Force -Path $runtime,$cache | Out-Null
    $env:PATH = "$runtime\git\cmd;$runtime\python;$runtime\python\Scripts;$env:SystemRoot\System32;$env:SystemRoot\System32\Wbem;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
    $env:PYTHONUTF8 = '1'
    $env:PYTHONNOUSERSITE = '1'
    Remove-Item Env:PYTHONHOME,Env:PYTHONPATH -ErrorAction SilentlyContinue
    $env:HOME = $env:USERPROFILE = "$runtime\profile"
    $env:APPDATA = "$env:HOME\Roaming"
    $env:LOCALAPPDATA = "$env:HOME\Local"
    $env:TMP = $env:TEMP = "$cache\tmp"
    $env:HF_HOME = "$cache\huggingface"
    $env:PIP_CACHE_DIR = "$cache\pip"
    $env:CUDA_CACHE_PATH = "$cache\cuda"
    $env:STRATA_DATA_DIR = "$PSScriptRoot\data"
    New-Item -ItemType Directory -Force -Path $env:TMP,$env:APPDATA,$env:LOCALAPPDATA | Out-Null


    $env:HOMEDRIVE = [IO.Path]::GetPathRoot($env:HOME).TrimEnd('\')
    $env:HOMEPATH = $env:HOME.Substring($env:HOMEDRIVE.Length)
    $env:GIT_CONFIG_NOSYSTEM = '1'
    $env:GIT_CONFIG_GLOBAL = "$env:HOME\.gitconfig"
    $env:GIT_CONFIG_COUNT = '1'
    $env:GIT_CONFIG_KEY_0 = 'http.sslBackend'
    $env:GIT_CONFIG_VALUE_0 = 'schannel'
    $env:PIP_CONFIG_FILE = 'nul'
    $env:PIP_ONLY_BINARY = ':all:'
    $env:PYTHONUSERBASE = "$env:HOME\python"
    $env:XDG_CACHE_HOME = $cache
    $env:TORCH_HOME = "$cache\torch"
    $env:TORCH_EXTENSIONS_DIR = "$cache\torch-extensions"
    $env:HF_HUB_CACHE = "$env:HF_HOME\hub"
    $env:HF_XET_CACHE = "$env:HF_HOME\xet"
    $env:HUGGINGFACE_HUB_CACHE = $env:HF_HUB_CACHE
    $env:TRITON_CACHE_DIR = "$cache\triton"
    $env:TORCHINDUCTOR_CACHE_DIR = "$cache\torchinductor"
    $env:PYTHONPYCACHEPREFIX = "$cache\pycache"
    $env:ProgramData = "$runtime\profile\ProgramData"
    $env:ALLUSERSPROFILE = $env:ProgramData
    $env:ProgramFiles = "$runtime\programs"
    ${env:ProgramFiles(x86)} = $env:ProgramFiles
    $env:ProgramW6432 = $env:ProgramFiles
    $env:PSModulePath = "$PSHOME\Modules"
    Get-ChildItem Env: | Where-Object Name -match '^(CUDA_PATH.*|CUDA_HOME|STRATA_NVCC|STRATA_VCVARS|VSINSTALLDIR|VCINSTALLDIR|VCToolsInstallDir|CMAKE_PREFIX_PATH|GIT_DIR|GIT_WORK_TREE|PIP_TARGET|PIP_PREFIX|PIP_USER|STRATA_(GGML_DIR|INSTALL_DIR|CONTROL_INSTALL|SETTINGS_FILE|DEFAULTS|GGUF_PY|SYCL_BIN|COMPONENTS_DIR|PREBUILT_URL)|HF_ASSETS_CACHE)$' | Remove-Item
    if (!(Test-Path -LiteralPath $python) -or !(Test-Path -LiteralPath $git) -or !(Test-Path -LiteralPath "$source\.git")) {
        $lock = [IO.File]::Open("$runtime\bootstrap.lock",'OpenOrCreate','ReadWrite','None')
    }
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    if (!(Test-Path -LiteralPath $python)) {
        Unpack 'https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.13.18%2B20261211-x86_64-pc-windows-msvc-install_only.tar.gz' 'B2BEEB6595D743546592A04C476F80B0F840073C04F281993B07499F7C80FA9E' 'python.tar.gz' 'python'
    }
    if (!(Test-Path -LiteralPath $git)) {
        $release = Invoke-RestMethod 'https://api.github.com/repos/git-for-windows/git/releases/latest'
        $asset = $release.assets | Where-Object name -match '^MinGit-[\d.]+-64-bit\.zip$' | Select-Object -First 1
        if ($asset.digest -notmatch '^sha256:([a-f0-9]{64})$') { throw 'Missing MinGit release checksum.' }
        Unpack $asset.browser_download_url $Matches[1] $asset.name 'git'
    }
    if (!(Test-Path -LiteralPath "$source\.git")) {
        if ($Mode -ne 'install') { throw 'Run install.bat first.' }
        $release = Invoke-RestMethod 'https://api.github.com/repos/simplexai-labs/PolyStrata/releases/latest'
        if ($release.tag_name -notmatch '^v\d+\.\d+\.\d+-poly\.\d+$') { throw 'Unexpected PolyStrata release tag.' }
        & $git clone --branch $release.tag_name -c core.autocrlf=false -c core.longpaths=true --depth 1 https://github.com/simplexai-labs/PolyStrata.git $source
        if ($LASTEXITCODE) { throw 'Git clone failed.' }
    }
    if ($lock) { $lock.Dispose(); $lock = $null }
    & $python "$PSScriptRoot\portable.py" $Mode $Id
    exit $LASTEXITCODE
} catch { [Console]::Error.WriteLine($_.Exception.Message); exit 1 }
finally { if ($lock) { $lock.Dispose() } }



