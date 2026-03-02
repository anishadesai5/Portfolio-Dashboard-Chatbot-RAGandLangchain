using PortfolioDashboard.Api.Models;

namespace PortfolioDashboard.Api.Data;

public interface ITransactionRepository
{
    Task<IReadOnlyList<Transaction>> GetAllAsync();
}
