def somente_v1(endpoints, **kwargs):
    """Documenta só a versão 1; as rotas antigas em /api/ continuam valendo, mas não aparecem no Swagger."""
    return [endpoint for endpoint in endpoints if endpoint[0].startswith("/api/v1/")]
