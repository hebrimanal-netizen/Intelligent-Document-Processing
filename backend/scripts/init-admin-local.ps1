# Initialise localement les identifiants bootstrap dans backend/.env.
# Le mot de passe est saisi en masque, n'est jamais affiche, et n'est ecrit
# que dans le fichier .env cible. Ce script ne redemarre pas FastAPI et ne
# cree aucun compte.

[CmdletBinding()]
param(
    [string]$EnvPath = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$script:BootstrapKeys = @(
    "IDP_BOOTSTRAP_USERNAME",
    "IDP_BOOTSTRAP_PASSWORD",
    "IDP_BOOTSTRAP_EMAIL"
)

function Get-DefaultEnvPath {
    $backendDir = Split-Path -Parent $PSScriptRoot
    return (Join-Path $backendDir ".env")
}

function ConvertTo-PlainSecureString {
    param([Parameter(Mandatory = $true)][Security.SecureString]$Secure)
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
    try {
        return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    }
    finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
}

function Clear-PlainSecret {
    param([ref]$Value)
    if ($null -ne $Value.Value) {
        $Value.Value = $null
    }
}

function Test-BootstrapUsername {
    param([string]$Username)
    $value = if ($null -eq $Username) { "" } else { $Username.Trim() }
    if ($value -notmatch '^[A-Za-z0-9._-]{3,64}$') {
        throw "Le nom d'utilisateur doit contenir 3 a 64 caracteres alphanumeriques, point, tiret ou souligne."
    }
    return $value
}

function Test-BootstrapEmail {
    param([string]$Email)
    if ($null -eq $Email) {
        return ""
    }
    $value = $Email.Trim().ToLowerInvariant()
    if (-not $value) {
        return ""
    }
    if ($value.Length -gt 255 -or $value -notmatch '^[^@\s]+@[^@\s]+\.[^@\s]+$') {
        throw "L'adresse e-mail est invalide."
    }
    return $value
}

function Test-BootstrapPassword {
    param([string]$Password)
    if ($null -eq $Password) {
        throw "Le mot de passe doit contenir entre 10 et 128 caracteres."
    }
    if ($Password.Length -lt 10 -or $Password.Length -gt 128) {
        throw "Le mot de passe doit contenir entre 10 et 128 caracteres."
    }
    if ($Password -notmatch '[A-Za-z]' -or $Password -notmatch '\d') {
        throw "Le mot de passe doit contenir au moins une lettre et un chiffre."
    }
    if ($Password -match '[\r\n\0]') {
        throw "Le mot de passe contient un caractere interdit."
    }
    return $Password
}

function ConvertTo-DotEnvQuotedValue {
    param([string]$Value)
    $escaped = $Value.Replace('\', '\\').Replace('"', '\"')
    return '"' + $escaped + '"'
}

function Read-MaskedPassword {
    param([string]$Prompt)
    $secure = Read-Host -Prompt $Prompt -AsSecureString
    if ($null -eq $secure -or $secure.Length -eq 0) {
        throw "Le mot de passe est obligatoire."
    }
    return $secure
}

function Update-BootstrapEnvFile {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Username,
        [Parameter(Mandatory = $true)][string]$Password,
        [string]$Email = ""
    )

    $resolved = $Path
    if (-not [System.IO.Path]::IsPathRooted($resolved)) {
        $resolved = Join-Path (Get-Location) $resolved
    }
    $fullPath = [System.IO.Path]::GetFullPath($resolved)
    $drive = [System.IO.Path]::GetPathRoot($fullPath)
    if ($drive -and $drive.ToUpperInvariant().StartsWith("F:")) {
        throw "Ecriture refusee sur F:."
    }
    if (-not (Test-Path -LiteralPath $fullPath -PathType Leaf)) {
        throw "Fichier .env introuvable."
    }

    $usernameValue = Test-BootstrapUsername -Username $Username
    $emailValue = Test-BootstrapEmail -Email $Email
    $passwordValue = Test-BootstrapPassword -Password $Password

    $bytes = [System.IO.File]::ReadAllBytes($fullPath)
    $hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $utf8 = New-Object System.Text.UTF8Encoding $false
    $text = if ($hasBom) {
        [System.Text.Encoding]::UTF8.GetString($bytes, 3, $bytes.Length - 3)
    }
    else {
        $utf8.GetString($bytes)
    }

    $newline = if ($text -match "`r`n") { "`r`n" } else { "`n" }
    $rawLines = [System.Collections.Generic.List[string]]::new()
    if ($text.Length -gt 0) {
        foreach ($line in ($text -split "`r`n|`n|`r", -1)) {
            $rawLines.Add($line)
        }
        if ($rawLines.Count -gt 0 -and $rawLines[$rawLines.Count - 1] -eq "" -and ($text.EndsWith("`n") -or $text.EndsWith("`r"))) {
            $rawLines.RemoveAt($rawLines.Count - 1)
        }
    }

    $replacements = @{
        "IDP_BOOTSTRAP_USERNAME" = ConvertTo-DotEnvQuotedValue -Value $usernameValue
        "IDP_BOOTSTRAP_PASSWORD" = ConvertTo-DotEnvQuotedValue -Value $passwordValue
        "IDP_BOOTSTRAP_EMAIL"    = ConvertTo-DotEnvQuotedValue -Value $emailValue
    }
    $seen = @{
        "IDP_BOOTSTRAP_USERNAME" = $false
        "IDP_BOOTSTRAP_PASSWORD" = $false
        "IDP_BOOTSTRAP_EMAIL"    = $false
    }

    $updated = New-Object System.Collections.Generic.List[string]
    foreach ($line in $rawLines) {
        $trimmed = $line.TrimStart()
        $matched = $false
        if ($trimmed -and -not $trimmed.StartsWith("#") -and $trimmed.Contains("=")) {
            $name = $trimmed.Split("=", 2)[0].Trim()
            if ($replacements.ContainsKey($name)) {
                $updated.Add("$name=$($replacements[$name])")
                $seen[$name] = $true
                $matched = $true
            }
        }
        if (-not $matched) {
            $updated.Add($line)
        }
    }

    foreach ($key in $script:BootstrapKeys) {
        if (-not $seen[$key]) {
            $updated.Add("$key=$($replacements[$key])")
        }
    }

    $output = [string]::Join($newline, $updated.ToArray()) + $newline
    $outBytes = $utf8.GetBytes($output)
    if ($hasBom) {
        $bom = [byte[]](0xEF, 0xBB, 0xBF)
        $withBom = New-Object byte[] ($bom.Length + $outBytes.Length)
        [Array]::Copy($bom, 0, $withBom, 0, $bom.Length)
        [Array]::Copy($outBytes, 0, $withBom, $bom.Length, $outBytes.Length)
        [System.IO.File]::WriteAllBytes($fullPath, $withBom)
    }
    else {
        [System.IO.File]::WriteAllBytes($fullPath, $outBytes)
    }

    $passwordValue = $null
    $replacements["IDP_BOOTSTRAP_PASSWORD"] = $null
}

function Invoke-InitAdminLocal {
    param([string]$TargetEnvPath)

    $path = if ($TargetEnvPath) { $TargetEnvPath } else { Get-DefaultEnvPath }
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Fichier .env introuvable. Copiez d'abord backend/.env.example vers backend/.env."
    }

    Write-Host "Initialisation locale du premier administrateur."
    Write-Host "Le mot de passe est saisi en masque et n'est jamais affiche."
    Write-Host "FastAPI ne sera pas redemarre par ce script."
    Write-Host ""
    Write-Host "Regles: nom 3-64 [A-Za-z0-9._-]; e-mail facultatif; mot de passe 10-128 caracteres avec au moins une lettre et un chiffre."
    Write-Host ""

    $username = Read-Host -Prompt "Nom d'utilisateur administrateur"
    $username = Test-BootstrapUsername -Username $username

    $email = Read-Host -Prompt "E-mail facultatif (Entree pour ignorer)"
    $email = Test-BootstrapEmail -Email $email

    $plain = $null
    $plainConfirm = $null
    try {
        $secure = Read-MaskedPassword -Prompt "Mot de passe (saisie masquee)"
        $secureConfirm = Read-MaskedPassword -Prompt "Confirmer le mot de passe"
        $plain = ConvertTo-PlainSecureString -Secure $secure
        $plainConfirm = ConvertTo-PlainSecureString -Secure $secureConfirm
        if ($plain -cne $plainConfirm) {
            throw "Les deux saisies du mot de passe ne correspondent pas."
        }
        $plain = Test-BootstrapPassword -Password $plain
        Update-BootstrapEnvFile -Path $path -Username $username -Password $plain -Email $email
    }
    finally {
        Clear-PlainSecret -Value ([ref]$plain)
        Clear-PlainSecret -Value ([ref]$plainConfirm)
        if (Get-Variable -Name secure -ErrorAction SilentlyContinue) {
            Remove-Variable -Name secure -ErrorAction SilentlyContinue
        }
        if (Get-Variable -Name secureConfirm -ErrorAction SilentlyContinue) {
            Remove-Variable -Name secureConfirm -ErrorAction SilentlyContinue
        }
    }

    Write-Host ""
    Write-Host "Les cles IDP_BOOTSTRAP_USERNAME, IDP_BOOTSTRAP_PASSWORD et IDP_BOOTSTRAP_EMAIL ont ete mises a jour."
    Write-Host "Le mot de passe n'a pas ete affiche."
    Write-Host "Etape suivante: redemarrez FastAPI pour creer le compte administrateur, uniquement lorsque vous etes pret."
}

$script:InitAdminLocalDotSourced = ($MyInvocation.InvocationName -eq ".")
if (-not $script:InitAdminLocalDotSourced) {
    Invoke-InitAdminLocal -TargetEnvPath $EnvPath
}
