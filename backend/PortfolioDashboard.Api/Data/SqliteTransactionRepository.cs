using Microsoft.Data.Sqlite;
using PortfolioDashboard.Api.Models;

namespace PortfolioDashboard.Api.Data;

public class SqliteTransactionRepository : ITransactionRepository
{
    private readonly string _connectionString;

    public SqliteTransactionRepository(IConfiguration configuration, IWebHostEnvironment env)
    {
        var dbPath = configuration["DatabasePath"]
            ?? throw new InvalidOperationException("DatabasePath is not configured.");

        // Resolve relative paths against the project content root (not the process CWD)
        if (!Path.IsPathRooted(dbPath))
            dbPath = Path.GetFullPath(dbPath, env.ContentRootPath);

        _connectionString = $"Data Source={dbPath}";
    }

    public async Task<IReadOnlyList<Transaction>> GetAllAsync()
    {
        var results = new List<Transaction>();

        await using var connection = new SqliteConnection(_connectionString);
        await connection.OpenAsync();

        var command = connection.CreateCommand();
        command.CommandText = @"
            SELECT id, ticker, trade_date, action, quantity, price, sector, market_cap
            FROM transactions
            ORDER BY trade_date ASC, id ASC";

        await using var reader = await command.ExecuteReaderAsync();
        while (await reader.ReadAsync())
        {
            results.Add(new Transaction
            {
                Id        = reader.GetInt32(0),
                Ticker    = reader.GetString(1),
                TradeDate = reader.GetString(2),
                Action    = reader.GetString(3),
                Quantity  = reader.GetInt32(4),
                Price     = reader.GetDecimal(5),
                Sector    = reader.GetString(6),
                MarketCap = reader.GetString(7),
            });
        }

        return results;
    }
}
