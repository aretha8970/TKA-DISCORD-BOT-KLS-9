import discord
from discord.ext import commands
from config import TOKEN
import sqlite3

DB = "tka.db"

def db():
    return sqlite3.connect(DB)

def question(subject):
    with db() as con:
        return con.execute("""SELECT id, question, option_a, option_b, option_c,
        option_d, answer, explanation FROM questions
        WHERE subject=? ORDER BY RANDOM() LIMIT 1""", (subject,)).fetchone()

def save(user, subject, correct):
    with db() as con:
        con.execute("INSERT INTO attempts(user_id, subject, is_correct) VALUES(?,?,?)",
                    (str(user), subject, int(correct)))

def score(user):
    with db() as con:
        return con.execute("""SELECT subject, COUNT(*), SUM(is_correct)
        FROM attempts WHERE user_id=? GROUP BY subject""", (str(user),)).fetchall()

def make_question_embed(subject, q, number):
    e = discord.Embed(title=f"{subject} | Soal #{number}", description=q[1],
                      color=discord.Color.blurple())
    for letter, option in zip("ABCD", q[2:6]):
        e.add_field(name=letter, value=option, inline=False)
    e.set_footer(text="Jawab soal. Tekan Berhenti jika ingin mengakhiri latihan.")
    return e

class Menu(discord.ui.View):
    @discord.ui.button(label="Mulai Latihan", style=discord.ButtonStyle.primary)
    async def latihan(self, interaction, button):
        await interaction.response.send_message("Pilih mata pelajaran:", view=Subject("latihan"), ephemeral=True)

    @discord.ui.button(label="Lihat Materi", style=discord.ButtonStyle.success)
    async def materi(self, interaction, button):
        await interaction.response.send_message("Pilih mata pelajaran:", view=Subject("materi"), ephemeral=True)

    @discord.ui.button(label="Lihat Nilai", style=discord.ButtonStyle.secondary)
    async def nilai(self, interaction, button):
        rows = score(interaction.user.id)
        if not rows:
            msg = "Kamu belum mengerjakan soal."
        else:
            msg = "\n".join(f"**{s.replace('_',' ').title()}**: {c or 0}/{n} benar"
                             for s, n, c in rows)
        await interaction.response.send_message(msg, ephemeral=True)

class Subject(discord.ui.View):
    def __init__(self, mode):
        super().__init__(timeout=180)
        self.mode = mode

    async def pilih(self, interaction, subject):
        if self.mode == "latihan":
            q = question(subject)
            if not q:
                await interaction.response.send_message("Belum ada soal di database.", ephemeral=True)
                return
            await interaction.response.send_message(
                embed=make_question_embed(subject, q, 1),
                view=Practice(subject, q, 1, interaction.user.id), ephemeral=True)
        else:
            with db() as con:
                rows = con.execute("SELECT title, content FROM materials WHERE subject=?",
                                   (subject,)).fetchall()
            if not rows:
                await interaction.response.send_message("Belum ada materi di database.", ephemeral=True)
                return
            await interaction.response.send_message(
                embed=discord.Embed(title=rows[0][0], description=rows[0][1][:4000],
                                    color=discord.Color.green()), ephemeral=True)
            for title, content in rows[1:]:
                await interaction.followup.send(
                    embed=discord.Embed(title=title, description=content[:4000],
                                        color=discord.Color.green()), ephemeral=True)

    @discord.ui.button(label="Matematika", style=discord.ButtonStyle.primary)
    async def math(self, interaction, button):
        await self.pilih(interaction, "matematika")

    @discord.ui.button(label="Bahasa Indonesia", style=discord.ButtonStyle.primary)
    async def indo(self, interaction, button):
        await self.pilih(interaction, "bahasa_indonesia")

class Practice(discord.ui.View):
    def __init__(self, subject, q, number, owner):
        super().__init__(timeout=None)
        self.subject, self.q, self.number, self.owner = subject, q, number, owner
        self.answered = False

    async def interaction_check(self, interaction):
        if interaction.user.id != self.owner:
            await interaction.response.send_message("Ini bukan sesi latihanmu.", ephemeral=True)
            return False
        return True

    async def jawab(self, interaction, choice):
        if self.answered:
            await interaction.response.send_message("Soal ini sudah dijawab. Lanjut ke soal berikutnya.", ephemeral=True)
            return
        self.answered = True
        correct = choice == self.q[6].upper()
        save(self.owner, self.subject, correct)
        result = "✅ Benar!" if correct else f"❌ Kurang tepat. Jawaban benar: **{self.q[6]}**."
        explanation = self.q[7] or "Belum ada pembahasan."
        embed = discord.Embed(title=f"Hasil Soal #{self.number}",
                              description=f"{result}\n\n**Pembahasan:** {explanation}",
                              color=discord.Color.green() if correct else discord.Color.red())
        await interaction.response.edit_message(embed=embed,
            view=Next(self.subject, self.number + 1, self.owner))

    @discord.ui.button(label="A", style=discord.ButtonStyle.secondary)
    async def a(self, interaction, button): await self.jawab(interaction, "A")

    @discord.ui.button(label="B", style=discord.ButtonStyle.secondary)
    async def b(self, interaction, button): await self.jawab(interaction, "B")

    @discord.ui.button(label="C", style=discord.ButtonStyle.secondary)
    async def c(self, interaction, button): await self.jawab(interaction, "C")

    @discord.ui.button(label="D", style=discord.ButtonStyle.secondary)
    async def d(self, interaction, button): await self.jawab(interaction, "D")

    @discord.ui.button(label="Berhenti", style=discord.ButtonStyle.danger, row=1)
    async def stop(self, interaction, button):
        await interaction.response.edit_message(content="Latihan dihentikan.", embed=None, view=None)

class Next(discord.ui.View):
    def __init__(self, subject, number, owner):
        super().__init__(timeout=None)
        self.subject, self.number, self.owner = subject, number, owner

    async def interaction_check(self, interaction):
        if interaction.user.id != self.owner:
            await interaction.response.send_message("Ini bukan sesi latihanmu.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Soal Berikutnya", style=discord.ButtonStyle.primary)
    async def lanjut(self, interaction, button):
        q = question(self.subject)
        if not q:
            await interaction.response.edit_message(content="Belum ada soal di database.", embed=None, view=None)
            return
        await interaction.response.edit_message(
            content=None, embed=make_question_embed(self.subject, q, self.number),
            view=Practice(self.subject, q, self.number, self.owner))

    @discord.ui.button(label="Berhenti", style=discord.ButtonStyle.danger)
    async def stop(self, interaction, button):
        await interaction.response.edit_message(content="Latihan dihentikan.", embed=None, view=None)

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot aktif: {bot.user}")

@bot.tree.command(name="mulai", description="Buka menu Persiapan TKA")
async def mulai(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Selamat datang di Persiapan TKA Kelas 9! Pilih fitur:",
        view=Menu(), ephemeral=True)

if __name__ == "__main__":
    if not TOKEN or TOKEN == "MASUKKAN_TOKEN_BOT_DI_SINI":
        raise ValueError("Masukkan token bot di config.py")
    bot.run(TOKEN)
