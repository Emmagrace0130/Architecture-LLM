namespace ArchitectureAI.Core.Models;

// Mirrors the Revit Command Package produced by the FastAPI backend
// (see packages/schemas and architecture spec section 12, Stage 7).
// This is the only shape the add-in trusts - never raw LLM output.
public sealed class CommandPackage
{
    public string SchemaVersion { get; init; } = "1.0";
    public string ProjectId { get; init; } = "";
    public string OperationId { get; init; } = "";
    public string RequiredRevitVersion { get; init; } = "";
    public List<RevitCommand> Commands { get; init; } = new();
}

public sealed class RevitCommand
{
    public string Type { get; init; } = "";
    public string ClientId { get; init; } = "";
    public Dictionary<string, object> Parameters { get; init; } = new();
}
