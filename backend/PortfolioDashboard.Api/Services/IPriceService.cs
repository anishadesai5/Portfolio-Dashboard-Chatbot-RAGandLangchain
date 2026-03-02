namespace PortfolioDashboard.Api.Services;

public interface IPriceService
{
    Task<decimal> GetLivePriceAsync(string ticker);
    Task<IReadOnlyDictionary<string, decimal>> GetLivePricesBatchAsync(IEnumerable<string> tickers);
}
