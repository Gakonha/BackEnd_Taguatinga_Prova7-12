# API REST da Biblioteca

Projeto desenvolvido por Antonio Medeiros.

API Flask com SQLite, JWT e controle de perfis usuario/administrador.

## Instalação

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

A API fica disponível em http://localhost:5000.

## Evidências dos testes obrigatórios

Teste todas as operações no Postman ou Thunder Client:

- Cadastro, consulta, atualização e exclusão de autores.
- Cadastro, consulta com autor, atualização e exclusão de livros.
- Cadastro e login de usuários.
- Acesso ao perfil com token válido e sem token.
- Restrição de cadastro de livros para usuário comum.
- Cadastro de livros pelo administrador.
- Respostas de erro para registros inexistentes.

Capture os resultados das requisições e adicione as evidências ao repositório ou à descrição da entrega no GitHub.

## Rotas

- `POST /cadastro` — cadastro de usuário
- `POST /login` — retorna JWT
- `GET /perfil` — exige JWT
- `GET /autores` e `GET /autores/<id>` — públicos
- `POST`, `PUT`, `DELETE /autores` — somente administrador
- `GET /livros` e `GET /livros/<id>` — públicos
- `POST`, `PUT`, `DELETE /livros` — somente administrador

Exemplo de envio do token:

```http
Authorization: Bearer SEU_TOKEN
```

Variável opcional:

```text
JWT_SECRET=sua-chave-secreta
```
