' Star_AIVoice 静默启动器：隐藏控制台，直接打开 GUI
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh  = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir
sh.Run """" & dir & "\Star_AIVoice.bat""", 0, False
