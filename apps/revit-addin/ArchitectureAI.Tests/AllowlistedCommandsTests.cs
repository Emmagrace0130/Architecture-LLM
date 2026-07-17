using ArchitectureAI.Core.Models;
using Xunit;

namespace ArchitectureAI.Tests;

public class AllowlistedCommandsTests
{
    [Fact]
    public void CreateWall_IsAllowlisted()
    {
        Assert.Contains("create_wall", AllowlistedCommands.Types);
    }

    [Fact]
    public void ArbitraryCode_IsNotAllowlisted()
    {
        Assert.DoesNotContain("execute_arbitrary_code", AllowlistedCommands.Types);
    }
}
