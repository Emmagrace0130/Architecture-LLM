using Autodesk.Revit.UI;

namespace ArchitectureAI.Addin;

public class ExternalApplication : IExternalApplication
{
    public Result OnStartup(UIControlledApplication application)
    {
        var panel = application.CreateRibbonPanel("Architecture AI");
        // TODO: add PushButtonData wired to an ExternalCommand once the
        // local API client and command queue exist (Phase 5).
        return Result.Succeeded;
    }

    public Result OnShutdown(UIControlledApplication application)
    {
        return Result.Succeeded;
    }
}
