using System.Text.Json;

namespace PortfolioDashboard.Api.Services;

public class YahooPriceService : IPriceService
{
    private readonly HttpClient _httpClient;
    private readonly ILogger<YahooPriceService> _logger;

    public YahooPriceService(HttpClient httpClient, ILogger<YahooPriceService> logger)
    {
        _httpClient = httpClient;
        _logger     = logger;
    }

    public async Task<decimal> GetLivePriceAsync(string ticker)
    {
        try
        {
            var url      = $"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1d";
            var response = await _httpClient.GetStringAsync(url);
            var doc      = JsonDocument.Parse(response);

            var meta = doc.RootElement
                          .GetProperty("chart")
                          .GetProperty("result")[0]
                          .GetProperty("meta");

            if (meta.TryGetProperty("regularMarketPrice", out var priceEl))
                return (decimal)priceEl.GetDouble();
        }
        catch (Exception ex)
        {
            _logger.LogWarning("Failed to fetch price for {Ticker}: {Message}", ticker, ex.Message);
        }

        return 0m;
    }

    public async Task<IReadOnlyDictionary<string, decimal>> GetLivePricesBatchAsync(
        IEnumerable<string> tickers)
    {
        var tickerList = tickers.ToList();
        var semaphore  = new SemaphoreSlim(15);

        var tasks = tickerList.Select(async t =>
        {
            await semaphore.WaitAsync();
            try   { return (t, await GetLivePriceAsync(t)); }
            finally { semaphore.Release(); }
        });

        var results = await Task.WhenAll(tasks);
        return results.ToDictionary(r => r.t, r => r.Item2);
    }
}
