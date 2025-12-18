import discord
from discord.ext import commands
from datetime import datetime
import sqlite3

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# =============================
# قاعدة البيانات
# =============================
conn = sqlite3.connect("attendance.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    user_id TEXT,
    username TEXT,
    date TEXT,
    check_in TEXT,
    check_out TEXT
)
""")
conn.commit()

# =============================
# أزرار الحضور
# =============================
class AttendanceView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="تسجيل دخول", style=discord.ButtonStyle.success, emoji="🟢")
    async def check_in(self, interaction: discord.Interaction, button: discord.ui.Button):
        now = datetime.now()
        التاريخ = now.strftime("%Y-%m-%d")
        الوقت = now.strftime("%H:%M:%S")

        c.execute("""
        SELECT * FROM attendance
        WHERE user_id=? AND date=? AND check_out IS NULL
        """, (str(interaction.user.id), التاريخ))

        if c.fetchone():
            await interaction.response.send_message(
                "❌ أنت مسجل دخول مسبقًا", ephemeral=True)
            return

        c.execute("""
        INSERT INTO attendance VALUES (?, ?, ?, ?, ?)
        """, (
            str(interaction.user.id),
            interaction.user.name,
            التاريخ,
            الوقت,
            None
        ))
        conn.commit()

        await interaction.response.send_message(
            f"✅ تم تسجيل دخولك بنجاح\n🕒 الوقت: {الوقت}",
            ephemeral=True
        )

    @discord.ui.button(label="تسجيل خروج", style=discord.ButtonStyle.danger, emoji="🔴")
    async def check_out(self, interaction: discord.Interaction, button: discord.ui.Button):
        now = datetime.now()
        الوقت = now.strftime("%H:%M:%S")

        c.execute("""
        UPDATE attendance
        SET check_out=?
        WHERE user_id=? AND check_out IS NULL
        """, (الوقت, str(interaction.user.id)))
        conn.commit()

        if c.rowcount == 0:
            await interaction.response.send_message(
                "❌ لم تقم بتسجيل الدخول بعد",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"🚪 تم تسجيل خروجك بنجاح\n🕒 الوقت: {الوقت}",
                ephemeral=True
            )

# =============================
# أمر إرسال لوحة الحضور
# =============================
@bot.command(name="لوحة")
@commands.has_permissions(administrator=True)
async def لوحة(ctx):
    embed = discord.Embed(
        title="📋 نظام الحضور والانصراف",
        description="""
🟢 تسجيل دخول: عند بدء الدوام  
🔴 تسجيل خروج: عند الانتهاء
        """,
        color=0x00ff00
    )
    await ctx.send(embed=embed, view=AttendanceView())

# =============================
# تشغيل البوت
# =============================
bot.run("MTQ1MDg2ODIwNTQ0MTY1MDczOQ.G5oeT2.qYlxlXC87BEskUzpqsd9wb3Vd1BEm460q_kyKU")
