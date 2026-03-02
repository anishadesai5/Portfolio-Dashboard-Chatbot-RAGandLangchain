using PortfolioDashboard.Api.Data;
using PortfolioDashboard.Api.Services;

var builder = WebApplication.CreateBuilder(args);

// ── Services ────────────────────────────────────────────────────────────────

builder.Services.AddControllers();

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(c =>
{
    c.SwaggerDoc("v1", new Microsoft.OpenApi.OpenApiInfo
    {
        Title   = "Portfolio Dashboard API",
        Version = "v1",
    });
});

builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
        policy.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());
});

// Data layer
builder.Services.AddScoped<ITransactionRepository, SqliteTransactionRepository>();

// Yahoo Finance typed HttpClient — User-Agent required to avoid 429 rejections
builder.Services.AddHttpClient<IPriceService, YahooPriceService>(client =>
{
    client.Timeout = TimeSpan.FromSeconds(15);
    client.DefaultRequestHeaders.UserAgent.ParseAdd(
        "Mozilla/5.0 (compatible; PortfolioDashboard/1.0)");
});

// Named HttpClient for the AI agent proxy (LLM responses can be slow)
builder.Services.AddHttpClient("AiAgent", client =>
{
    client.Timeout = TimeSpan.FromSeconds(120);
});

builder.Services.AddScoped<IPortfolioService, PortfolioService>();

// ── Pipeline ────────────────────────────────────────────────────────────────

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI(c =>
    {
        c.SwaggerEndpoint("/swagger/v1/swagger.json", "Portfolio Dashboard API v1");
        c.RoutePrefix = "swagger";
    });
}

app.UseCors();
app.MapControllers();
app.Run();
