using Microsoft.AspNetCore.Mvc;
using System.Text;

namespace PortfolioDashboard.Api.Controllers;

[ApiController]
[Route("api")]
public class ChatController : ControllerBase
{
    private readonly IHttpClientFactory _httpClientFactory;
    private readonly IConfiguration _configuration;

    public ChatController(IHttpClientFactory httpClientFactory, IConfiguration configuration)
    {
        _httpClientFactory = httpClientFactory;
        _configuration     = configuration;
    }

    /// <summary>Proxies { "message": "..." } to the Python AI agent and returns its response.</summary>
    [HttpPost("chat")]
    public async Task<IActionResult> Chat()
    {
        var aiAgentUrl = (_configuration["AiAgentUrl"] ?? "http://localhost:8000").TrimEnd('/');

        using var reader = new StreamReader(Request.Body, Encoding.UTF8);
        var body = await reader.ReadToEndAsync();

        if (string.IsNullOrWhiteSpace(body))
            return BadRequest(new { error = "Request body cannot be empty." });

        var client   = _httpClientFactory.CreateClient("AiAgent");
        var content  = new StringContent(body, Encoding.UTF8, "application/json");
        var response = await client.PostAsync($"{aiAgentUrl}/chat", content);
        var responseBody = await response.Content.ReadAsStringAsync();

        return Content(responseBody, "application/json");
    }
}
