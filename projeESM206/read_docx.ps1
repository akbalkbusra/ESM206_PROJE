$file = Get-ChildItem -Filter "*.docx" | Select-Object -First 1
if (-not $file) {
    Write-Output "No docx file found"
    exit
}
$zipPath = "$($file.Directory)\temp_extract.zip"
Copy-Item -Path $file.FullName -Destination $zipPath -Force
$tempPath = "$($file.Directory)\temp_docx_extract"
Expand-Archive -Path $zipPath -DestinationPath $tempPath -Force
[xml]$xml = Get-Content "$tempPath\word\document.xml" -Encoding UTF8
$ns = New-Object System.Xml.XmlNamespaceManager($xml.NameTable)
$ns.AddNamespace("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main")
$nodes = $xml.SelectNodes("//w:p", $ns)
foreach ($node in $nodes) {
    $texts = $node.SelectNodes(".//w:t", $ns)
    $line = ""
    foreach ($t in $texts) {
        $line += $t.InnerText
    }
    if ($line -ne "") {
        Write-Output $line
    }
}
Remove-Item -Recurse -Force $tempPath
Remove-Item -Force $zipPath
