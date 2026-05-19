import discord
from discord import app_commands
from mcrcon import MCRcon
from mcstatus import BedrockServer
import asyncio
import os

# Configurações do Servidor de Minecraft
MC_IP = "198.89.99.248"
MC_PORT = 25582 
RCON_PORT = 25575 # Porta padrão RCON
RCON_PASSWORD = "2010"

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print(f"Comandos sincronizados!")

bot = MyBot()

def run_rcon_command(command):
    try:
        with MCRcon(MC_IP, RCON_PASSWORD, port=RCON_PORT) as mcr:
            response = mcr.command(command)
            return response if response else "Comando executado com sucesso."
    except Exception as e:
        return f"Erro ao conectar ao RCON: {e}. Verifique se o RCON está ativado no server.properties com a porta 25575."

@bot.event
async def on_ready():
    print(f'Bot online como {bot.user}')
    await bot.change_presence(activity=discord.Game(name="Minecraft Bedrock"))

@bot.tree.command(name="status", description="Verifica o status do servidor Bedrock")
async def status(interaction: discord.Interaction):
    await interaction.response.defer()
    try:
        server = BedrockServer.lookup(f"{MC_IP}:{MC_PORT}")
        status = await server.async_status()
        
        embed = discord.Embed(title="📊 Status do Warden Craft", color=discord.Color.blue())
        embed.add_field(name="IP", value=f"`{MC_IP}:{MC_PORT}`", inline=False)
        embed.add_field(name="Versão", value=status.version.name, inline=True)
        embed.add_field(name="Jogadores", value=f"{status.players.online}/{status.players.max}", inline=True)
        embed.add_field(name="Mapa", value=status.map_name, inline=True)
        
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(f"❌ Erro ao verificar status: {e}")

@bot.tree.command(name="ban", description="Bane um jogador do servidor")
@app_commands.describe(jogador="Nome do jogador a ser banido", motivo="Motivo do banimento")
async def ban(interaction: discord.Interaction, jogador: str, motivo: str = "Não especificado"):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Permissão negada.", ephemeral=True)
        return
    
    await interaction.response.defer()
    response = run_rcon_command(f"ban {jogador} {motivo}")
    await interaction.followup.send(f"🔨 **Ban:** `{jogador}`\n**Motivo:** {motivo}\n**Resposta:** {response}")

@bot.tree.command(name="kick", description="Expulsa um jogador do servidor")
@app_commands.describe(jogador="Nome do jogador a ser expulso", motivo="Motivo da expulsão")
async def kick(interaction: discord.Interaction, jogador: str, motivo: str = "Não especificado"):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Permissão negada.", ephemeral=True)
        return

    await interaction.response.defer()
    response = run_rcon_command(f"kick {jogador} {motivo}")
    await interaction.followup.send(f"👢 **Kick:** `{jogador}`\n**Motivo:** {motivo}\n**Resposta:** {response}")

@bot.tree.command(name="cmd", description="Envia um comando direto para o console")
@app_commands.describe(comando="O comando que você quer enviar")
async def cmd(interaction: discord.Interaction, comando: str):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Permissão negada.", ephemeral=True)
        return

    await interaction.response.defer()
    response = run_rcon_command(comando)
    await interaction.followup.send(f"💻 **Console:** `{comando}`\n**Resposta:** {response}")

if __name__ == "__main__":
    token = "MTUwNjA2ODEzNjEzMzEzNjUyNQ.GcTZyM.02OEBmIikkSKdAMOWr1YTK0aeRA2kLCpYfogIM"
    bot.run(token)
