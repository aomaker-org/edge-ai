$samples = (Get-Counter '\Processor(_Total)\% Processor Time', '\Thermal Zone Information(*)\Temperature' -ErrorAction SilentlyContinue).CounterSamples
$cpu = 0
$temp = 0
foreach ($s in $samples) {
    if ($s.Path -like '*temperature*') {
        $temp = [math]::Round($s.CookedValue - 273.15, 1)
    } else {
        $cpu = [math]::Round($s.CookedValue, 1)
    }
}
Write-Output "CPU: $cpu % | Temp: $temp C"
