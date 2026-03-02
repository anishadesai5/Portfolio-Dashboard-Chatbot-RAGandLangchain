using PortfolioDashboard.Api.Data;
using PortfolioDashboard.Api.Models;

namespace PortfolioDashboard.Api.Services;

public class PortfolioService : IPortfolioService
{
    private readonly ITransactionRepository _repo;
    private readonly IPriceService _priceService;

    public PortfolioService(ITransactionRepository repo, IPriceService priceService)
    {
        _repo         = repo;
        _priceService = priceService;
    }

    // ── Holdings calculation (mirrors Python _compute_holdings) ────────────

    private static Dictionary<string, (int Qty, decimal CostBasis, string Sector, string MarketCap)>
        ComputeHoldings(IReadOnlyList<Transaction> transactions)
    {
        var data = new Dictionary<string, (int Qty, decimal CostBasis, string Sector, string MarketCap)>();

        foreach (var t in transactions)
        {
            if (!data.ContainsKey(t.Ticker))
                data[t.Ticker] = (0, 0m, t.Sector, t.MarketCap);

            var h = data[t.Ticker];

            if (t.Action == "BUY")
            {
                data[t.Ticker] = (
                    h.Qty + t.Quantity,
                    h.CostBasis + t.Quantity * t.Price,
                    h.Sector,
                    h.MarketCap
                );
            }
            else if (t.Action == "SELL" && h.Qty > 0)
            {
                // Reduce cost basis proportionally (average-cost method)
                decimal ratio = (decimal)t.Quantity / h.Qty;
                data[t.Ticker] = (
                    h.Qty - t.Quantity,
                    h.CostBasis - h.CostBasis * ratio,
                    h.Sector,
                    h.MarketCap
                );
            }
        }

        return data.Where(kvp => kvp.Value.Qty > 0)
                   .ToDictionary(kvp => kvp.Key, kvp => kvp.Value);
    }

    private async Task<IReadOnlyList<Holding>> BuildHoldingsAsync(
        Dictionary<string, (int Qty, decimal CostBasis, string Sector, string MarketCap)> positions)
    {
        var prices = await _priceService.GetLivePricesBatchAsync(positions.Keys);

        return positions.Select(kvp =>
        {
            var (ticker, h) = (kvp.Key, kvp.Value);
            var price        = prices.GetValueOrDefault(ticker, 0m);
            var avgCost      = h.Qty > 0 ? h.CostBasis / h.Qty : 0m;
            var currentValue = price * h.Qty;
            var gainLoss     = currentValue - h.CostBasis;
            var gainLossPct  = h.CostBasis > 0 ? gainLoss / h.CostBasis * 100m : 0m;

            return new Holding
            {
                Ticker       = ticker,
                Quantity     = h.Qty,
                AvgCost      = Math.Round(avgCost, 2),
                LivePrice    = Math.Round(price, 2),
                CostBasis    = Math.Round(h.CostBasis, 2),
                CurrentValue = Math.Round(currentValue, 2),
                GainLoss     = Math.Round(gainLoss, 2),
                GainLossPct  = Math.Round(gainLossPct, 4),
                Sector       = h.Sector,
                MarketCap    = h.MarketCap,
            };
        }).ToList();
    }

    // ── Public methods ──────────────────────────────────────────────────────

    public async Task<IReadOnlyList<Transaction>> GetTransactionsAsync() =>
        await _repo.GetAllAsync();

    public async Task<IReadOnlyList<Holding>> GetHoldingsAsync()
    {
        var transactions = await _repo.GetAllAsync();
        var positions    = ComputeHoldings(transactions);
        var holdings     = await BuildHoldingsAsync(positions);
        return holdings.OrderByDescending(h => h.CurrentValue).ToList();
    }

    public async Task<PortfolioSummary> GetSummaryAsync()
    {
        var holdings     = await GetHoldingsAsync();
        var totalCost    = holdings.Sum(h => h.CostBasis);
        var totalValue   = holdings.Sum(h => h.CurrentValue);
        var gainLoss     = totalValue - totalCost;
        var gainLossPct  = totalCost > 0 ? gainLoss / totalCost * 100m : 0m;

        return new PortfolioSummary
        {
            TotalCostBasis    = Math.Round(totalCost, 2),
            TotalCurrentValue = Math.Round(totalValue, 2),
            TotalGainLoss     = Math.Round(gainLoss, 2),
            TotalGainLossPct  = Math.Round(gainLossPct, 4),
            HoldingCount      = holdings.Count,
        };
    }

    public async Task<IReadOnlyList<SectorBreakdown>> GetBySectorAsync()
    {
        var holdings   = await GetHoldingsAsync();
        var totalValue = holdings.Sum(h => h.CurrentValue);

        return holdings
            .GroupBy(h => h.Sector)
            .Select(g => new SectorBreakdown
            {
                Sector                = g.Key,
                TotalValue            = Math.Round(g.Sum(h => h.CurrentValue), 2),
                PercentageOfPortfolio = totalValue > 0
                    ? Math.Round(g.Sum(h => h.CurrentValue) / totalValue * 100m, 4)
                    : 0m,
            })
            .OrderByDescending(s => s.TotalValue)
            .ToList();
    }

    public async Task<IReadOnlyList<MarketCapBreakdown>> GetByMarketCapAsync()
    {
        var holdings   = await GetHoldingsAsync();
        var totalValue = holdings.Sum(h => h.CurrentValue);

        return holdings
            .GroupBy(h => h.MarketCap)
            .Select(g => new MarketCapBreakdown
            {
                MarketCap             = g.Key,
                TotalValue            = Math.Round(g.Sum(h => h.CurrentValue), 2),
                PercentageOfPortfolio = totalValue > 0
                    ? Math.Round(g.Sum(h => h.CurrentValue) / totalValue * 100m, 4)
                    : 0m,
            })
            .OrderByDescending(m => m.TotalValue)
            .ToList();
    }

    public async Task<IReadOnlyList<Holding>> GetTopPerformersAsync(int count = 5)
    {
        var holdings = await GetHoldingsAsync();
        return holdings.OrderByDescending(h => h.GainLossPct).Take(count).ToList();
    }
}
