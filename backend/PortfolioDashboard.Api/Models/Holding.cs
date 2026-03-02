namespace PortfolioDashboard.Api.Models;

public class Holding
{
    public string Ticker { get; set; } = string.Empty;
    public int Quantity { get; set; }
    public decimal AvgCost { get; set; }
    public decimal LivePrice { get; set; }
    public decimal CostBasis { get; set; }
    public decimal CurrentValue { get; set; }
    public decimal GainLoss { get; set; }
    public decimal GainLossPct { get; set; }
    public string Sector { get; set; } = string.Empty;
    public string MarketCap { get; set; } = string.Empty;
}
