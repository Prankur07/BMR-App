# Silent Print Investigation Plan

## Problem
Silent printing returns HTTP 200 success but nothing physically prints on HP LaserJet M1005 (USB001, Class Driver).

## What Works
- `print /d:"Hewlett-Packard HP LaserJet M1005" file.txt` from cmd.exe → prints successfully

## What Doesn't Work
- GDI drawing via `win32ui.CreateDC()` + `TextOut()` → success response, no print
- Raw PCL via `WritePrinter()` → success response, no print
- ShellExecute "print"/"printto" → error 31
- `out-printer` PowerShell → no output

## Root Cause Hypotheses

| Hypothesis | Evidence | Test |
|------------|----------|------|
| **Print processor mismatch** - Class Driver expects specific format | `print` command works (uses system print processor) | Check what data type `print` command uses |
| **USB port buffering** - USB001 needs specific protocol | Jobs disappear from queue without printing | Monitor port with USB sniffer |
| **Driver doesn't support RAW/TEXT** | TEXT mode fails with "invalid datatype" | Enum supported datatypes |
| **Spooler settings** - "Print directly to printer" vs spool | Default is spooling | Check printer properties → Advanced |
| **PCL/ESC-P required** - HP LaserJet needs PCL commands | Raw text sent as-is may not work | Send proper PCL header |

## Investigation Steps

### 1. Check what `print` command actually sends
- Enable spooler logging
- Capture the print job data
- Compare with our raw data

### 2. Enum printer supported datatypes
```python
win32print.EnumPrinterDataEx(hprinter, "Datatypes")
```

### 3. Check printer advanced settings
- "Print directly to printer" vs "Spool print documents"
- Print processor: `winprint.dll` vs `hpcpp64.dll` etc.
- Datatype: RAW, TEXT, EMF, XPS

### 4. Try EMF (Enhanced Metafile) format
- Windows native format for GDI
- `CreateEnhMetaFile()` → `PlayEnhMetaFile()` on printer DC

### 5. Alternative: Use `print` command programmatically
```python
subprocess.run(['cmd', '/c', f'print /d:"{printer}" "{temp_file}"'], shell=True)
```
This is what we know works.

## Recommended Approach

**Short term:** Use `subprocess.run(['print', '/d:...', file])` since it works reliably.

**Long term:** Fix GDI/RAW printing by:
1. Finding correct print processor/datatype for this driver
2. Or generating PCL properly with page formatting
3. Or using EMF spool format

## Next Action
Run investigation script to enumerate printer datatypes and print processor.