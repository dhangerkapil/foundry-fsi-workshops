# Set up local working copies of the Ignite 2026 lab repos.
# Code runs outside OneDrive (virtual environments, node_modules and azd state sync badly), so each lab
# gets its own clone under %USERPROFILE%\IgniteLabs\<folder>, checked out at the commit the guide was written against.
#
# usage (PowerShell 7):
#   .\setup-workspace.ps1                 # all labs
#   .\setup-workspace.ps1 -Lab W1         # only labs whose folder starts with W1
#   .\setup-workspace.ps1 -Latest         # use the latest main instead of the pinned commit
param(
  [string]$Lab = '',
  [string]$Target = (Join-Path $HOME 'IgniteLabs'),
  [switch]$Latest
)

$labs = [ordered]@{
  'W1-LTG1185-support-agent'         = @('microsoft/ignite26-LTG1185', '3826cb26fe02ce57a711d32b3aa74d32a9596736')
  'W2-LAB673-foundry-iq'             = @('microsoft/ignite26-LAB673',  '7c5b48f53c5a653a17655c9ad148086f4386eb73')
  'W3-LAB664-content-understanding'  = @('microsoft/ignite26-LAB664',  'a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f')
  'W4-LAB663-model-router-optimizer' = @('microsoft/ignite26-LAB663',  'f5b60e97fe37af255c82d6bb057747f48a6a76b3')
  'W4-LAB661-continuous-improvement' = @('microsoft/ignite26-LAB661',  'd0dddf1f52204c080f101b34573298ae54fb4ce4')
  'W5-LAB662-agent-governance'       = @('microsoft/ignite26-LAB662',  '3f81b549d5ea676dd08d03d2d3aaf980b2e5de3c')
  'W5-LAB684-zero-trust-for-ai'      = @('microsoft/ignite26-LAB684',  'b460b31048e951615b7c44362adef09179dda1f5')
  'W5-LAB667-multi-agent'            = @('microsoft/ignite26-LAB667',  '56c0a42cabdb53b16c52947ea515cc48ff4dfaf9')
  'W6-BRK244-voice-agents'           = @('microsoft/ignite26-BRK244',  '33172f4f3a840b9406b48596699c9f57750d6528')
  'W1-BRK240-agent-platform-demo'    = @('microsoft/ignite26-BRK240',  '6e62b97599969a24d566557f6ffac467250e6076')
  'W1-LTG1203-foundry-toolkit'       = @('carlotta94c/ignite26-ltg1203', '2a1d3524525870122b772c2c7d1233497fb0dae9')
  'W2-BRK300-agentic-retrieval'      = @('microsoft/ignite26-BRK300',  'f0f2d75552bc76ded01aeb8d365acf6eaea91a60')
  'W2-BRK301-microsoft-iq-agents'    = @('microsoft/ignite26-brk301',  '6e196c5a51ea9081936b2681190f52e362d0dd89')
  'W4-THR979-foundry-token-costs'    = @('microsoft/ignite26-THR979',  '039a26448b26232fc5c8ef0492fe3dbad1c1175a')
  'W5-LAB722-aca-multitenant-agents' = @('microsoft/ignite26-LAB722',  'ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7')
  'W5-THR1001-domain-agents-governance' = @('emilielundblad/ignite26-many-domain-agents', 'd2abdc2e5951a511223a6075d50a2fb94483ecdf')
}


New-Item -ItemType Directory -Force $Target | Out-Null
foreach ($name in $labs.Keys) {
  if ($Lab -and -not $name.StartsWith($Lab)) { continue }
  $repo, $sha = $labs[$name]
  $dest = Join-Path $Target $name
  $key = $repo.Replace('/', '__')
  if (Test-Path (Join-Path $dest '.git')) { Write-Host "skip  $name (already set up at $dest)"; continue }
  $src = "https://github.com/$repo.git"

  Write-Host "clone $name  <-  $src"
  git -c core.longpaths=true clone --quiet $src $dest
  if ($LASTEXITCODE -ne 0) { Write-Warning "clone failed for $name"; continue }
  git -C $dest config core.longpaths true
  git -C $dest remote set-url origin "https://github.com/$repo.git"
  if (-not $Latest) {
    git -C $dest checkout --quiet -B lab $sha 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Warning "$name : pinned commit $sha not found, staying on the default branch" }
  }
  if (Test-Path (Join-Path $dest '.gitattributes')) {
    if ((Get-Content (Join-Path $dest '.gitattributes') -Raw) -match 'filter=lfs') {
      git -C $dest lfs pull 2>$null | Out-Null
    }
  }
  Write-Host "ok    $name  ->  $dest"
}
Write-Host "`nOpen a lab with:  code `"$Target\<folder>`"   and follow the matching guide on the site."
