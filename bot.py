import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, Button, Modal, TextInput
import asyncio, time, os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", 0))
OWNER_IDS = [int(x) for x in os.getenv("OWNER_IDS", "").split(",") if x]

MAP = {
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ғ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ',
    'k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'s','t':'ᴛ',
    'u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ',
    'A':'ᴀ','B':'ʙ','C':'ᴄ','D':'ᴅ','E':'ᴇ','F':'ғ','G':'ɢ','H':'ʜ','I':'ɪ','J':'ᴊ',
    'K':'ᴋ','L':'ʟ','M':'ᴍ','N':'ɴ','O':'ᴏ','P':'ᴘ','Q':'ǫ','R':'ʀ','S':'s','T':'ᴛ',
    'U':'ᴜ','V':'ᴠ','W':'ᴡ','X':'x','Y':'ʏ','Z':'ᴢ'
}
def font(text):
    return "".join(MAP.get(c, c) for c in text)

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ANTI RAID / ANTI NUKE
join_times = []
raid_mode = False

@bot.event
async def on_member_join(member):
    global raid_mode
    now = time.time()
    join_times.append(now)
    join_times[:] = [t for t in join_times if now - t < 10]
    if len(join_times) > 5 and not raid_mode:
        raid_mode = True
        guild = member.guild
        await guild.edit(verification_level=discord.VerificationLevel.highest)
        for m in guild.members:
            if m.joined_at and (now - m.joined_at.timestamp() < 15) and not m.bot:
                try: await m.kick(reason="Anti-Raid Eclissi RP")
                except: pass

@bot.event
async def on_guild_channel_delete(channel):
    guild = channel.guild
    async for entry in guild.audit_log(limit=1, action=discord.AuditLogAction.channel_delete):
        if entry.user.id not in OWNER_IDS and entry.user != bot.user:
            try:
                await guild.ban(entry.user, reason="Anti-Nuke: canale cancellato")
                await channel.clone(reason="Ripristino Anti-Nuke")
            except: pass

@bot.event
async def on_guild_role_delete(role):
    guild = role.guild
    async for entry in guild.audit_log(limit=1, action=discord.AuditLogAction.role_delete):
        if entry.user.id not in OWNER_IDS and entry.user != bot.user:
            try: await guild.ban(entry.user, reason="Anti-Nuke: ruolo cancellato")
            except: pass

# PING
pinged_users = set()
@bot.event
async def on_message(message):
    if message.author.bot: return
    if bot.user in message.mentions:
        if message.author.id not in pinged_users:
            pinged_users.add(message.author.id)
            await message.channel.send(f"{message.author.mention} si caro dimmi")
            await asyncio.sleep(30)
            pinged_users.discard(message.author.id)
        return
    await bot.process_commands(message)

# MODAL
class CittadinanzaModal(Modal, title="🪪 Cittadinanza Eclissi RP"):
    nome = TextInput(label="Nome e Cognome RP")
    eta = TextInput(label="Età RP")
    storia = TextInput(label="Storia del personaggio", style=discord.TextStyle.paragraph)
    async def on_submit(self, interaction):
        ch = discord.utils.get(interaction.guild.text_channels, name=f"🪪・{font('cittadinanza')}")
        if ch: await ch.send(f"**Nuova Cittadinanza - ECLISSI RP** da {interaction.user.mention}\nNome: {self.nome}\nEtà: {self.eta}\nStoria: {self.storia}")
        await interaction.response.send_message("✅ Richiesta inviata!", ephemeral=True)

class PortoModal(Modal, title="🔫 Porto d'Armi Eclissi RP"):
    nome = TextInput(label="Nome e Cognome RP")
    motivo = TextInput(label="Perché vuoi il porto d'armi?", style=discord.TextStyle.paragraph)
    precedenti = TextInput(label="Hai precedenti penali? Si/No")
    async def on_submit(self, interaction):
        ch = discord.utils.get(interaction.guild.text_channels, name=f"🔫・{font('porto-darmi')}")
        if ch: await ch.send(f"**Nuovo Porto d'Armi** da {interaction.user.mention}\nNome: {self.nome}\nMotivo: {self.motivo}\nPrecedenti: {self.precedenti}")
        await interaction.response.send_message("✅ Richiesta inviata!", ephemeral=True)

class PatenteModal(Modal, title="🚗 Patente Eclissi RP"):
    nome = TextInput(label="Nome e Cognome RP")
    tipo = TextInput(label="Patente A / B / C ?")
    async def on_submit(self, interaction):
        ch = discord.utils.get(interaction.guild.text_channels, name=f"🚗・{font('patente')}")
        if ch: await ch.send(f"**Nuova Patente** da {interaction.user.mention}\nNome: {self.nome}\nTipo: {self.tipo}")
        await interaction.response.send_message("✅ Richiesta inviata!", ephemeral=True)

class StaffModal(Modal, title="👮 Bando Staff Eclissi RP"):
    nome = TextInput(label="Nome e Cognome + Età reale")
    esperienza = TextInput(label="Hai già fatto staff? Dove?", style=discord.TextStyle.paragraph)
    regole = TextInput(label="Scrivi TUTTE le regole che conosci", style=discord.TextStyle.paragraph, placeholder="1. No RDM, 2. No VDM, 3. No Metagaming, 4. No Powergaming...")
    perche = TextInput(label="Perché vuoi entrare nello staff?", style=discord.TextStyle.paragraph)
    ore = TextInput(label="Quante ore al giorno puoi stare online?")
    async def on_submit(self, interaction):
        ch = discord.utils.get(interaction.guild.text_channels, name=f"👮・{font('bando-staff')}")
        if ch: await ch.send(f"**Nuovo Bando Staff - ECLISSI RP** da {interaction.user.mention}\nNome: {self.nome}\nEsperienza: {self.esperienza}\n**Regole scritte da lui:**\n{self.regole}\nPerché: {self.perche}\nOre: {self.ore}")
        await interaction.response.send_message("✅ Candidatura inviata!", ephemeral=True)

class TicketView(View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🎫 Apri Ticket", style=discord.ButtonStyle.blurple, custom_id="ticket_open")
    async def open_ticket(self, interaction: discord.Interaction, button: Button):
        guild = interaction.guild
        for ch in guild.text_channels:
            if ch.name == f"ticket-{interaction.user.name.lower()}":
                await interaction.response.send_message("Hai già un ticket aperto!", ephemeral=True); return
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True)}
        ch = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites)
        await ch.send(f"{interaction.user.mention} 🎫 Ticket aperto su **ECLISSI RP**! Scrivi il tuo problema.\nPer chiudere: `/close`")
        await interaction.response.send_message(f"Ticket creato: {ch.mention}", ephemeral=True)

class RichiesteView(View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🪪 Cittadinanza", style=discord.ButtonStyle.green, custom_id="citt")
    async def citt(self, i, b): await i.response.send_modal(CittadinanzaModal())
    @discord.ui.button(label="🔫 Porto d'Armi", style=discord.ButtonStyle.red, custom_id="porto")
    async def porto(self, i, b): await i.response.send_modal(PortoModal())
    @discord.ui.button(label="🚗 Patente", style=discord.ButtonStyle.blurple, custom_id="pat")
    async def pat(self, i, b): await i.response.send_modal(PatenteModal())
    @discord.ui.button(label="👮 Bando Staff", style=discord.ButtonStyle.gray, custom_id="staff")
    async def staff(self, i, b): await i.response.send_modal(StaffModal())

@bot.tree.command(name="setup", description="Crea tutti i canali di ECLISSI RP")
@app_commands.checks.has_permissions(administrator=True)
async def setup_slash(interaction: discord.Interaction):
    g = interaction.guild
    cats = {
        f"🌑・{font('eclissi-rp')}": [f"📜・{font('regolamento')}", f"📢・{font('annunci')}", f"🎫・{font('ticket')}", f"📸・{font('foto-eclissi')}"],
        f"📝・{font('richieste')}": [f"🪪・{font('cittadinanza')}", f"🔫・{font('porto-darmi')}", f"🚗・{font('patente')}", f"👮・{font('bando-staff')}"],
        f"💬・{font('chat')}": [f"💬・{font('generale')}", f"🤖・{font('bot')}", f"🎮・{font('gaming')}"],
        f"🔊・{font('vocali')}": [f"🌑・{font('eclissi-city')}", f"🔊・{font('centro')}", f"🔊・{font('staff')}"],
    }
    await interaction.response.defer(ephemeral=True)
    for cat_name, channels in cats.items():
        cat = discord.utils.get(g.categories, name=cat_name) or await g.create_category(cat_name)
        for ch_name in channels:
            if not discord.utils.get(g.channels, name=ch_name):
                if cat_name.startswith("🔊"): await g.create_voice_channel(ch_name, category=cat)
                else: await g.create_text_channel(ch_name, category=cat)
    await interaction.followup.send("✅ Canali di **ECLISSI RP** creati!", ephemeral=True)

@bot.tree.command(name="ticket", description="Manda il pannello ticket")
@app_commands.checks.has_permissions(administrator=True)
async def ticket_slash(interaction: discord.Interaction):
    embed = discord.Embed(title=f"🎫 {font('ticket eclissi')}", description="Clicca il bottone per aprire un ticket", color=0x2b2d31)
    await interaction.response.send_message(embed=embed, view=TicketView())

@bot.tree.command(name="close", description="Chiude il ticket")
async def close_slash(interaction: discord.Interaction):
    if interaction.channel.name.startswith("ticket-"):
        await interaction.response.send_message("Chiusura ticket in 5 secondi...")
        await asyncio.sleep(5); await interaction.channel.delete()
    else:
        await interaction.response.send_message("Questo non è un ticket!", ephemeral=True)

@bot.tree.command(name="richieste", description="Manda il pannello richieste")
@app_commands.checks.has_permissions(administrator=True)
async def richieste_slash(interaction: discord.Interaction):
    embed = discord.Embed(title=f"📝 {font('richieste eclissi')}", description="Scegli cosa vuoi richiedere su ECLISSI RP", color=0x2b2d31)
    await interaction.response.send_message(embed=embed, view=RichiesteView())

@bot.tree.command(name="cittadinanza", description="Richiedi la cittadinanza")
async def citt_slash(interaction: discord.Interaction):
    await interaction.response.send_modal(CittadinanzaModal())

@bot.tree.command(name="porto-darmi", description="Richiedi il porto d'armi")
async def porto_slash(interaction: discord.Interaction):
    await interaction.response.send_modal(PortoModal())

@bot.tree.command(name="patente", description="Richiedi la patente")
async def patente_slash(interaction: discord.Interaction):
    await interaction.response.send_modal(PatenteModal())

@bot.tree.command(name="bando-staff", description="Candidati per lo staff")
async def staff_slash(interaction: discord.Interaction):
    await interaction.response.send_modal(StaffModal())

@bot.tree.command(name="ssu", description="Annuncia SERVER APERTO")
@app_commands.checks.has_permissions(administrator=True)
async def ssu_slash(interaction: discord.Interaction):
    embed = discord.Embed(title="🟢 SSU - SERVER START UP", description="**SERVER ECLISSI RP APERTO!** 🌑\n\nEntra ora! La città ti aspetta.\n\nRegole: No RDM, No VDM, No Metagaming", color=0x00ff00)
    await interaction.response.send_message("@everyone", embed=embed)

@bot.tree.command(name="ssd", description="Annuncia SERVER CHIUSO")
@app_commands.checks.has_permissions(administrator=True)
async def ssd_slash(interaction: discord.Interaction):
    embed = discord.Embed(title="🔴 SSD - SERVER SHUT DOWN", description="**SERVER ECLISSI RP CHIUSO** 🌑\n\nGrazie a tutti per aver giocato! Ci vediamo al prossimo SSU ❤️", color=0xff0000)
    await interaction.response.send_message("@everyone", embed=embed)

@bot.tree.command(name="comandi", description="Mostra tutti i comandi")
async def comandi_slash(interaction: discord.Interaction):
    txt = "**🌑 ECLISSI RP - COMANDI**\n\n`/setup` → crea canali\n`/ticket` → pannello ticket\n`/close` → chiude ticket\n`/richieste` → pannello richieste\n`/cittadinanza` → cittadinanza\n`/porto-darmi` → porto d'armi\n`/patente` → patente\n`/bando-staff` → bando staff\n`/ssu` → server aperto\n`/ssd` → server chiuso\n`/comandi` → questa lista"
    await interaction.response.send_message(txt, ephemeral=True)

@bot.event
async def on_ready():
    bot.add_view(TicketView()); bot.add_view(RichiesteView())
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizzati {len(synced)} slash commands")
    except Exception as e:
        print(e)
    print(f"Bot online come {bot.user} - ECLISSI RP")

bot.run(TOKEN)