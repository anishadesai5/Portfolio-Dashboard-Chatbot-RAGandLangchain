namespace PortfolioDashboard.Api.Models;

public class SectorBreakdown
{
    public string Sector { get; set; } = string.Empty;
    public decimal TotalValue { get; set; }
    public decimal PercentageOfPortfolio { get; set; }
}
