using PortfolioDashboard.Api.Models;

namespace PortfolioDashboard.Api.Services;

public interface IPortfolioService
{
    Task<PortfolioSummary> GetSummaryAsync();
    Task<IReadOnlyList<Holding>> GetHoldingsAsync();
    Task<IReadOnlyList<SectorBreakdown>> GetBySectorAsync();
    Task<IReadOnlyList<MarketCapBreakdown>> GetByMarketCapAsync();
    Task<IReadOnlyList<Holding>> GetTopPerformersAsync(int count = 5);
    Task<IReadOnlyList<Transaction>> GetTransactionsAsync();
}
