namespace PortfolioDashboard.Api.Models;

public class PortfolioSummary
{
    public decimal TotalCostBasis { get; set; }
    public decimal TotalCurrentValue { get; set; }
    public decimal TotalGainLoss { get; set; }
    public decimal TotalGainLossPct { get; set; }
    public int HoldingCount { get; set; }
}
