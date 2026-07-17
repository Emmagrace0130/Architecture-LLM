namespace ArchitectureAI.Core.Models;

// Section 13 of the build spec: start with a small, explicit command set.
// The add-in must reject any RevitCommand.Type not in this set.
public static class AllowlistedCommands
{
    public static readonly IReadOnlySet<string> Types = new HashSet<string>
    {
        "create_level",
        "create_grid",
        "create_wall",
        "create_floor",
        "create_room",
        "place_door",
        "place_window",
        "place_family_instance",
        "add_room_separation_line",
        "add_dimension",
        "add_tag",
        "set_approved_parameters",
    };
}
