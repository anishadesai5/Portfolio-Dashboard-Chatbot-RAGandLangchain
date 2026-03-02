namespace PortfolioDashboard.Api.Models;

public class Transaction
{
    public int Id { get; set; }
    public string Ticker { get; set; } = string.Empty;
    public string TradeDate { get; set; } = string.Empty;
    public string Action { get; set; } = string.Empty;
    public int Quantity { get; set; }
    public decimal Price { get; set; }
    public string Sector { get; set; } = string.Empty;
    public string MarketCap { get; set; } = string.Empty;
}
