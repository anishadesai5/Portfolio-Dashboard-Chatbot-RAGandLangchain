namespace PortfolioDashboard.Api.Models;

public class MarketCapBreakdown
{
    public string MarketCap { get; set; } = string.Empty;
    public decimal TotalValue { get; set; }
    public decimal PercentageOfPortfolio { get; set; }
}
