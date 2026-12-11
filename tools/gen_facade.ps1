python "$PSScriptRoot\gen_facade.py" `
    --classic "C:\Users\Lacey\Downloads\SexLabFrameworkAE_v166d\scripts\Source" `
    --slpp "D:\Development\SexLabpp\dist\Source\Scripts" `
    --slso "C:\Users\Lacey\Downloads\SexLab-Separate-Orgasm 2023-01-16\00_CORE\SexLabFramework AE\Scripts\Source" `
    --out "$PSScriptRoot\..\build\facade" `
    --contract "$PSScriptRoot\..\contract\sexlab.json"
exit $LASTEXITCODE
