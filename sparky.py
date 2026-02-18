import random
import discord
from discord.ext import commands
import os
import json
import os
TOKEN = os.getenv("TOKEN")
bot.run(TOKEN)

# ----------------------------
# 🔧 CONFIG
# ----------------------------

CATEGORY_ID = 1473380624629895438

FOUNDER_ROLE = 1473314167313141976
OWNER_ROLE = 1473364439016144907

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

COUNTER_FILE = "ticket_counter.json"

# ----------------------------
# 🎫 Ticket Counter System
# ----------------------------

def get_ticket_number():
    if not os.path.exists(COUNTER_FILE):
        with open(COUNTER_FILE, "w") as f:
            json.dump({"count": 0}, f)

    with open(COUNTER_FILE, "r") as f:
        data = json.load(f)

    data["count"] += 1

    with open(COUNTER_FILE, "w") as f:
        json.dump(data, f)

    return data["count"]

# ----------------------------
# 🔒 Close Ticket View (Permanent)
# ----------------------------

class CloseTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🔒 Close Ticket",
        style=discord.ButtonStyle.red,
        custom_id="close_ticket_button"
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.channel.delete()

# ----------------------------
# 🎟 Ticket Panel View (Permanent)
# ----------------------------

class TicketPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🎟 Create Ticket",
        style=discord.ButtonStyle.blurple,
        custom_id="create_ticket_button"
    )
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        category = guild.get_channel(CATEGORY_ID)

        ticket_number = get_ticket_number()
        ticket_name = f"ticket-{ticket_number}"

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(view_channel=True)
        }

        ticket_channel = await guild.create_text_channel(
            name=ticket_name,
            overwrites=overwrites,
            category=category
        )

        # Get Founder & Owner roles
        role_founder = guild.get_role(FOUNDER_ROLE)
        role_owner = guild.get_role(OWNER_ROLE)

        # Mention user + roles
        mentions = f"{interaction.user.mention}"

        if role_founder:
            mentions += f" {role_founder.mention}"

        if role_owner:
            mentions += f" {role_owner.mention}"

        embed = discord.Embed(
            title="🌸 Support Ticket Opened",
            description="Our team will assist you shortly.\nClick the button below to close this ticket when finished.",
            color=0x9b59b6
        )

        embed.set_footer(text="SparkingTool • Premium Ticket System")

        await ticket_channel.send(
            content=mentions,
            embed=embed,
            view=CloseTicket()
        )

        await interaction.followup.send(
            f"✅ Ticket created: {ticket_channel.mention}",
            ephemeral=True
        )

# ----------------------------
# 🚀 When Bot Starts
# ----------------------------

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    bot.add_view(TicketPanel())
    bot.add_view(CloseTicket())

# ----------------------------
# 📌 Command To Send Panel
# ----------------------------

@bot.command()
async def panel(ctx):
    embed = discord.Embed(
        title="🎟 SparkingTool Support Panel",
        description="━━━━━━━━━━━━━━━━━━\n\nClick the button below to open a support ticket.\nFounder and Owner will be notified.\n\n━━━━━━━━━━━━━━━━━━",
        color=0x9b59b6
    )

    embed.set_footer(text="SparkingTool • Ticket System")

    await ctx.send(embed=embed, view=TicketPanel())

#GIVAWAY PART
import asyncio
import random
from datetime import datetime, timedelta, timezone

# ----------------------------
# 🎉 Giveaway View
# ----------------------------

class GiveawayView(discord.ui.View):
    def __init__(self, duration, winners, prize):
        super().__init__(timeout=None)
        self.entries = []
        self.duration = duration
        self.winners = winners
        self.prize = prize
        self.message = None

    @discord.ui.button(label="🎁 Enter", style=discord.ButtonStyle.primary)
    async def enter_button(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user in self.entries:
            await interaction.response.send_message(
                "❌ You already entered!",
                ephemeral=True
            )
            return

        self.entries.append(interaction.user)

        # Update entry counter live
        embed = self.message.embeds[0]
        embed.set_footer(text=f"Winners: {self.winners} • Entries: {len(self.entries)}")
        await self.message.edit(embed=embed, view=self)

        await interaction.response.send_message(
            "✅ You entered the giveaway!",
            ephemeral=True
        )

# ----------------------------
# 🎉 Giveaway Command
# ----------------------------

@bot.command()
async def giveaway(ctx, duration: str, winners: int, *, prize: str):

    try:
        if duration.endswith("mo"):
            time_value = int(duration[:-2])
            total_seconds = time_value * 30 * 24 * 60 * 60
            time_text = f"{time_value} month" if time_value == 1 else f"{time_value} months"

        else:
            time_unit = duration[-1]
            time_value = int(duration[:-1])

            if time_unit == "m":
                total_seconds = time_value * 60
                time_text = f"{time_value} minute" if time_value == 1 else f"{time_value} minutes"

            elif time_unit == "h":
                total_seconds = time_value * 60 * 60
                time_text = f"{time_value} hour" if time_value == 1 else f"{time_value} hours"

            elif time_unit == "d":
                total_seconds = time_value * 24 * 60 * 60
                time_text = f"{time_value} day" if time_value == 1 else f"{time_value} days"

            elif time_unit == "w":
                total_seconds = time_value * 7 * 24 * 60 * 60
                time_text = f"{time_value} week" if time_value == 1 else f"{time_value} weeks"

            else:
                await ctx.send("❌ Use m, h, d, w, or mo")
                return

    except:
        await ctx.send("❌ Example: !giveaway 10m 1 Nitro")
        return

    # 🇮🇳 Indian Time
    from datetime import datetime, timedelta, timezone
    import asyncio
    import random

    ist = timezone(timedelta(hours=5, minutes=30))
    end_time = datetime.now(ist) + timedelta(seconds=total_seconds)

    embed = discord.Embed(
        title=f"💎 {prize}",
        description="Click the button below to enter!",
        color=0x9b59b6
    )

    embed.add_field(
        name="⏳ Ends:",
        value=f"in {time_text}\n({end_time.strftime('%B %d, %Y %I:%M %p IST')})",
        inline=False
    )

    embed.add_field(
        name="👑 Hosted by:",
        value=ctx.author.mention,
        inline=False
    )

    embed.set_footer(text=f"Winners: {winners} • Entries: 0")

    view = GiveawayView(total_seconds, winners, prize)
    message = await ctx.send(embed=embed, view=view)
    view.message = message

    await asyncio.sleep(total_seconds)

    await message.edit(view=None)

    if not view.entries:
        await ctx.send("🎉 Giveaway ended! No one entered.")
        return

    selected = random.sample(view.entries, min(winners, len(view.entries)))

    for winner in selected:
        await ctx.send(
            f"""
━━━━━━━━━━━━━━━━━━
🎉 **GIVEAWAY ENDED** 🎉

🏆 {winner.mention} **IS THE WINNER OF THE GIVEAWAY!**
📩 Please make a ticket to claim your prize.

💎 Prize: **{prize}**
━━━━━━━━━━━━━━━━━━
"""
        )

bot.run(TOKEN)
