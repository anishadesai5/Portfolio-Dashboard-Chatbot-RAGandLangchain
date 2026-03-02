using Microsoft.AspNetCore.Mvc;
using PortfolioDashboard.Api.Services;

namespace PortfolioDashboard.Api.Controllers;

[ApiController]
[Route("api/portfolio")]
public class PortfolioController : ControllerBase
{
    private readonly IPortfolioService _portfolioService;

    public PortfolioController(IPortfolioService portfolioService)
    {
        _portfolioService = portfolioService;
    }

    /// <summary>Returns total cost basis, current value, and overall gain/loss %.</summary>
    [HttpGet("summary")]
    public async Task<IActionResult> GetSummary() =>
        Ok(await _portfolioService.GetSummaryAsync());

    /// <summary>Returns one row per ticker: quantity held, avg cost, live price, gain/loss.</summary>
    [HttpGet("holdings")]
    public async Task<IActionResult> GetHoldings() =>
        Ok(await _portfolioService.GetHoldingsAsync());

    /// <summary>Returns breakdown by sector with total value and portfolio percentage.</summary>
    [HttpGet("by-sector")]
    public async Task<IActionResult> GetBySector() =>
        Ok(await _portfolioService.GetBySectorAsync());

    /// <summary>Returns breakdown by market cap with total value and portfolio percentage.</summary>
    [HttpGet("by-marketcap")]
    public async Task<IActionResult> GetByMarketCap() =>
        Ok(await _portfolioService.GetByMarketCapAsync());

    /// <summary>Returns top 5 tickers sorted by gain/loss % descending.</summary>
    [HttpGet("top-performers")]
    public async Task<IActionResult> GetTopPerformers() =>
        Ok(await _portfolioService.GetTopPerformersAsync(5));

    /// <summary>Returns all rows from the transactions table.</summary>
    [HttpGet("transactions")]
    public async Task<IActionResult> GetTransactions() =>
        Ok(await _portfolioService.GetTransactionsAsync());
}
