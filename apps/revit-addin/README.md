# Revit Add-In (Windows only)

This project cannot be built or run until you're on Windows with Revit
installed. `ArchitectureAI.Core` and `ArchitectureAI.Tests` are plain .NET 8
and could build on macOS/Linux too, but there was no local `dotnet` SDK
available when this was scaffolded, so they haven't been build-verified yet -
run `dotnet build` on this solution as your first step after installing the
.NET SDK.

## Setup once you're on Windows

1. Install Revit and note the version (2024, 2025, ...).
2. Install the matching .NET SDK:
   - Revit 2025+: .NET 8 SDK
   - Revit 2024 and earlier: .NET Framework 4.8 dev pack, and change
     `TargetFramework` in `ArchitectureAI.Addin.csproj` from `net8.0-windows`
     to `net48`.
3. `ArchitectureAI.Addin.csproj` references `RevitAPI.dll` / `RevitAPIUI.dll`
   via `$(RevitInstallPath)`, which defaults to
   `C:\Program Files\Autodesk\Revit <RevitVersion>`. Build with the right
   version if it's not 2025:
   ```
   dotnet build -p:RevitVersion=2024
   ```
4. Generate a real GUID for `AddInId` in `ArchitectureAI.addin` (the one
   there now is a placeholder) - e.g. `[guid]::NewGuid()` in PowerShell.
5. Copy `ArchitectureAI.addin` and the build output into Revit's add-in
   folder (`%APPDATA%\Autodesk\Revit\Addins\<version>\`), or point Revit at
   it via the all-users add-in path - see the Autodesk add-in registration
   docs linked in the build spec (section 29).
6. `ExternalApplication.cs` currently just registers an empty ribbon panel.
   Wire up the dockable panel, API client, command queue, and `ExternalEvent`
   handler per spec sections 13/24 (Phase 5) before it does anything real.

## Why split into three projects

- `ArchitectureAI.Core` - plain C# models (command package schema, allowlist).
  No Revit dependency, portable, unit-testable anywhere.
- `ArchitectureAI.Addin` - the actual Revit add-in. Only this project touches
  `RevitAPI`/`RevitAPIUI`.
- `ArchitectureAI.Tests` - xunit tests against Core.
