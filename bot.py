# bot.py

import os
import discord 
from discord.ext import commands
import asyncio # Necessário para usar o 'sleep'

# --- CONFIGURAÇÃO INICIAL ---
intents = discord.Intents.default()
# Lembre-se de LIGAR estas no Painel do Discord!
intents.members = True 
intents.message_content = True 

bot = commands.Bot(command_prefix='!', intents=intents)

# Armazenamento simples de estoque
ESTOQUE = {
    "conta_001": {"login": "usuario123", "senha": "senha_segura", "status": "disponível"},
    "conta_002": {"login": "usuario456", "senha": "outra_senha", "status": "disponível"},
}
# --- FIM CONFIGURAÇÃO INICIAL ---

@bot.event
async def on_ready():
    """Confirma que o bot está logado e funcionando."""
    print(f'Bot logado como {bot.user.name} - Pronto para trades!')

# --- COMANDO DE CRIAÇÃO DE TICKET (!comprar) ---
@bot.command()
async def comprar(ctx):
    """Cria um canal privado (ticket) para iniciar uma compra."""
    if not isinstance(ctx.channel, discord.TextChannel):
        return

    # 1. Definições de Permissões (Só o autor e o bot podem ver)
    overwrites = {
        ctx.guild.default_role: discord.PermissionOverwrite(read_messages=False),
        ctx.author: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        ctx.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
    }

    try:
        # 2. Criação do Canal
        ticket_channel = await ctx.guild.create_text_channel(
            name=f'ticket-{ctx.author.name}',
            category=ctx.channel.category, 
            overwrites=overwrites
        )

        # 3. Resposta Automática no Ticket
        await ticket_channel.send(
            f"Bem-vindo(a), {ctx.author.mention}! **Seu ticket de compra foi criado.**\n"
            "Envie o comprovante de pagamento. Nosso estoque atual é: `conta_001`, `conta_002`."
        )

        await ctx.send(f'{ctx.author.mention}, seu ticket foi aberto em {ticket_channel.mention}.', delete_after=10)
        await ctx.message.delete()
        
    except discord.Forbidden:
        await ctx.send("Erro: Eu não tenho permissão para criar canais.")
    except Exception as e:
        print(f"Erro ao criar ticket: {e}")
        await ctx.send("Ocorreu um erro ao criar seu ticket.")


# --- COMANDO DE CONFIRMAÇÃO DE PAGAMENTO (!confirmar) ---
@bot.command()
@commands.has_permissions(administrator=True) # Apenas administradores podem usar
async def confirmar(ctx, id_conta: str):
    """Comando para administradores confirmarem o pagamento e enviarem a conta."""

    if id_conta not in ESTOQUE or ESTOQUE[id_conta]["status"] != "disponível":
        await ctx.send(f"Erro: ID da conta **{id_conta}** não encontrado ou já foi vendido.", delete_after=15)
        return

    conta = ESTOQUE[id_conta]

    # Envio da Conta ao Usuário
    await ctx.send(
        f"✅ **PAGAMENTO CONFIRMADO!**\n\n"
        f"Aqui estão os dados da sua conta **{id_conta}**:\n"
        f"**Login:** `{conta['login']}`\n"
        f"**Senha:** `{conta['senha']}`\n\n"
        "Obrigado por comprar conosco! Este ticket será fechado em 10 segundos."
    )

    # Atualiza o Status
    ESTOQUE[id_conta]["status"] = "vendido"

    # Fechamento do Ticket
    await ctx.send("Fechando o ticket em 10 segundos...")
    await asyncio.sleep(10) 
    await ctx.channel.delete()

# --- RODAR O BOT ---
try:
    # Tenta obter o token da variável de ambiente (definida no Railway)
    token = os.environ.get('BOT_TOKEN')
    if token:
        bot.run(token)
    else:
        print("ERRO: Variável de ambiente 'BOT_TOKEN' não encontrada. O bot não pode ser iniciado.")

except discord.errors.LoginFailure:
    print("ERRO: O token do bot está incorreto. Verifique se o token inserido é válido.")
except Exception as e:
    print(f"Erro durante a execução do bot: {e}")
  
