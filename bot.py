# bot.py
# Бот-модератор ККК (Комару, Комуги, Кокоа)
# Требуется: Python 3.10+, aiogram v3
# Установка: pip install aiogram

import os
import asyncio
import random
import time
from aiogram.utils.text_decorations import html_decoration as html
from aiogram import Bot, Dispatcher, types
from aiogram.types import ChatPermissions
from aiogram import F

TOKEN = os.environ["BOT_TOKEN"]
PANCHAN_GIFS = [
    "CgACAgIAAyEFAAMBaHDOqQADCWsdZGv47AauO7uUM-ChnLPMFl5yAAJ7ZQACItKIS40pqs-6cr-wPQQ",
    "CgACAgIAAyEFAAMBaHDOqQADGWsdZPB9X0t7kIusnUQbemIYDBJyAAIQaAACpQAByEuABYhOqks_QD0E",
    "CgACAgIAAxkBAAM_ax5HR2ibd-Qr1dQ3lwHmzjJA5yQAAlebAAIna5BKzLUzcPkoX6o9BA",
    "CgACAgIAAxkBAANBax5HUbtpZKjPSQePNh6Kg_eT-KcAArGqAALhgbhLSm2P7nOHmc49BA",
    "CgACAgIAAxkBAANDax5HlEb9ATAvaQ2bPeoNtcTk9YYAAme1AAJfydBI5gxjhx2RToI9BA",
    "CgACAgIAAxkBAANFax5IAVWpZXYH7hLOFNUmm2YuTDoAAgiqAAK5TGhLZF9plzkkcJc9BA",
    "CgACAgIAAxkBAANHax5IAhH6imHQngTe91uGXPuylrAAAleSAAJlcrlI1iKV_FOZ4mo9BA",
    "CgACAgIAAxkBAANJax5IBLAtykLUHC16SYeWme-X6nEAAsOpAAKu_jhIzn5ug51yFtY9BA",
    "CgACAgIAAxkBAANLax5IU0pDsq31FL_QX2Vo-qahOJAAA24AArr0sEtPW9AlNKrWnT0E",
]
KOMARU_GIFS = [
    "CgACAgIAAxkBAANXax5LbWcsaqhChW9rAv0tYqlBoPQAAkKeAAIXtTBJmpAwJqUbTNc9BA",
    "CgACAgIAAxkBAANZax5Ld1CceUUAARMUOtolN8hvddsUAAJJogACL414SXTT4kEmMQAB0T0E",
    "CgACAgIAAxkBAANbax5Lebvo0OydDsquJidwAVhZqLAAAq-jAAJXZEhIvVnSJL-uhNM9BA",
    "CgACAgIAAxkBAANdax5LgF8JhMjMZxbkvtLs18MzpyEAAkWtAALLfLFIYMKGgSJXa1A9BA",
    "CgACAgIAAxkBAANfax5Lg9Ng4kTkJJKKlOzLJSqP0SsAAibDAAKtwiBIONzlvxWruZ89BA",
    "CgACAgIAAxkBAANhax5LibIptO-gyC5A52Dvxf_Muw0AAm6pAALFbOlLPO_-AAFr4v_UPQQ",
    "CgACAgIAAxkBAANjax5LjqI9Fq-UbiwdRQePuK9WpF8AAsCfAAIuH8FIbGCa9pe3wus9BA",
]

MUTE_TRIGGER = "замолкни"
BAN_TRIGGER = "банан"
UNMUTE_TRIGGER = "размолкни"
UNBAN_TRIGGER = "разбанан"

BOT_ID = None
BOT_USERNAME = ""

# Кеш username -> user_id. Заполняется автоматически из сообщений.
USER_CACHE: dict[str, int] = {}

WELCOME_TEXT = (
    "<b>Привет, путник!</b> Это бесплатный форк оригинального бота фура.\n"
    "Команды можно узнать написав /commands.\n"
)

COMMANDS_TEXT = (
    "<b>Команды бота ФурА</b>\n\n"
    "<b>В группах</b> (реплаем или упоминанием @username):\n"
    "• замолкни [уровень] - мут\n"
    "• размолкни - снять мут\n"
    "• банан [уровень] - бан\n"
    "• разбанан - снять бан\n\n"
    "<b>Развлекательные команды:</b>\n"
    "• /panchan - рандомная гифка с панчаном\n"
    "• /komaru - рандомная гифка с комару\n\n"
    "<b>Уровни мута и бана:</b> слабо, средне, мощно, ультра, мега\n\n"
    "<b>Мут:</b> 15 мин/45 мин/1 час/2 часа/навсегда\n"
    "<b>Бан:</b> 1 день/3 дня/1 неделя/15 дней/навсегда\n\n"
    "<b>Примеры:</b>\n"
    "• замолкни мощно @username\n"
    "• банан ультра @username\n"
    "• замолкни средне (реплаем)\n"
    "• размолкни @username\n"
    "• разбанан (реплаем)\n\n"
)

UNMUTE_PERMISSIONS = ChatPermissions(
    can_send_messages=True,
    can_send_audios=True,
    can_send_documents=True,
    can_send_photos=True,
    can_send_videos=True,
    can_send_video_notes=True,
    can_send_voice_notes=True,
    can_send_polls=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
)

# ============================================================
#  УРОВНИ
# ============================================================

LEVELS = {
    "слабо": {
        "minutes": 15, "label": "15 минут",
        "ban_minutes": 1440, "ban_label": "1 день",
        "phrases": [
            "15 минут молчанки, {user}. комару забрала твои бананчики, и скоро их доест)",
            "слабо? ну сиди 15 минут, подумай о поведении. комуги недовольна тобой",
            "{user}, кокоа не выспалась, а ты под горячую лапу попал. 15 минут тишины",
            "мяу. это значит помолчи 15 минут, {user}",
            "ты наказан: должен гладить комару 15 минут, {user}. или это не наказание? но молчать все равно будешь!",
            "слабенький мут, всего лишь 15 минут, но комару уже обижена на тебя."
        ],
        "ban_phrases": [
            "{user}, 1 день бана. комару машет лапкой вслед.",
            "слабый банан: {user} гуляет сутки. комуги довольна, кокоа спит.",
            "день без чата, {user}. кокоа говорит «прощай»",
            "сутки снаружи, {user}. бананчики подождут.",
            "денек без чата, {user}, будь послушнее! комару доедает твои бананчики..."
        ],
    },
    "средне": {
        "minutes": 45, "label": "45 минут",
        "ban_minutes": 4320, "ban_label": "3 дня",
        "phrases": [
            "{user}, 45 минут. комару уже все бананчики съела",
            "средний уровень: комуги планирует нападение на кокоа, а ты пока в муте. 45 минут",
            "кокоа грустит из-за тебя, {user}. 45 минут молчания, чтобы она успокоилась.",
            "три кошки, один мут. 45 минут — как раз чтобы комару вздремнуть, {user}",
            "среднячок: 45 минут в муте. кошки шепчутся про тебя какой ты негодяй, {user}...",
            "только чтение на 45 минут, достаточно для обдумывания того, что ты нарушил."
        ],
        "ban_phrases": [
            "{user}, 3 дня бана. комару успеет трижды доесть бананчики, а то и больше.",
            "средний бан: 3 дня снаружи. комуги планирует, кокоа спит",
            "три дня без чата, {user}. кошки даже не скучают по тебе, нарушителю.",
            "{user}, 3 дня. кокоа не заметит, а комару рада.",
            "3 дня пролетят быстро, но кошки будут в обиде долго."
        ],
    },
    "мощно": {
        "minutes": 60, "label": "1 час",
        "ban_minutes": 10080, "ban_label": "1 неделя",
        "phrases": [
            "мощно! {user}, час без сообщений. комару за это время найдет много бананчеке.",
            "{user}, комуги и кокоа ушли спать, а ты в муте на час. кошачий режим",
            "час тишины для {user}. за это время комару точно выспится.",
            "мощный мут: {user} медитирует с кокоа. 60 минут.",
            "отдыхай час с кошками, {user}, а мы отдохнем от тебя.",
        ],
        "ban_phrases": [
            "мощный бан! {user}, неделя снаружи. комару говорит наконец-то...",
            "{user}, неделя бана. комуги и кокоа устроили праздник.",
            "неделя без чата для {user}. три кошки наконец довольны.",
            "{user}, мощно вылетел на неделю. бананчики в безопасности.",
        ],
    },
    "ультра": {
        "minutes": 120, "label": "2 часа",
        "ban_minutes": 21600, "ban_label": "15 дней",
        "phrases": [
            "ультра! {user}, 2 часа — это почти как три кошки подряд. не одобряют)",
            "{user}, ты в ультра-муте. комуги уже трижды спланировала нападение на комару и кокоа одновременно, а ты всё читаешь. 2 часа)",
            "2 часа тишины. комару говорит: бананчики не спасут. наслаждайся видом, {user}",
            "ультра мутик: {user} уходит в кошачий астрал на 2 часа. кокоа даже не заметит",
            "мы с кошками ультанули и мутанули тебя на 2 часа, чтобы ты сделал уроки, а не болтал, {user}",
        ],
        "ban_phrases": [
            "ультра бан, {user}, 15 дней снаружи. это уже отпуск для всех",
            "{user}, 15 дней бана. комуги строит планы на месяц вперёд",
            "15 дней без {user}. комару говорит «наконец-то тишина без него...»",
            "{user}, ультра-бан на 15 дней. кокоа тебя забудет",
        ],
    },
    "мега": {
        "minutes": None, "label": "навсегда",
        "ban_minutes": None, "ban_label": "навсегда",
        "phrases": [
            "мега. {user}, ты теперь легенда тишины для всего ККК. запомним тебя таким.",
            "{user}, это мега-кнопка. бананчики закончились. навсегда, к сожалению.",
            "вечный режим «только чтение». комуги и кокоа уже празднуют, а комару просто рада тишине. навсегда, {user}",
            "мега. {user}, даже комару не сможет тебя размутить. это навсегда",
        ],
        "ban_phrases": [
            "ты в мега бане, {user}. мы тебя запомним как самого злостного нарушителя.",
            "{user} теперь в мега бане. ты будешь обязан гладить всех кошек вечность. без перерыва.",
            "комару тебя не одобряет, {user}. это значит, что ты не должен здесь находиться, и тебе пора отдыхать вечность, только уже в бане.",
            "ты украл бананчеке у комару, {user}, и тебя повязала кокоа когда ты убегал. ты теперь должен находиться в бане вечность.",
        ],
    },
}

# ============================================================
#  БОТ
# ============================================================

bot = Bot(token=TOKEN)
dp = Dispatcher()


async def is_admin(message: types.Message) -> bool:
    try:
        member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    except Exception:
        return False
    return member.status in ("administrator", "creator")


# ============================================================
#  КЕШ И РЕЗОЛВ ЮЗЕРНЕЙМОВ
# ============================================================

def cache_user(user):
    """Запоминаем username -> id из любого увиденного User."""
    if user and getattr(user, "username", None):
        USER_CACHE[user.username.lower()] = user.id


async def resolve_username(username: str) -> int | None:
    """
    @username -> user_id.
    Сначала кеш. Потом getChat (сработает для каналов/супергрупп).
    Для обычных юзеров Telegram не даёт прямого API — только через накопленный кеш.
    """
    key = username.lstrip("@").lower()
    if key in USER_CACHE:
        return USER_CACHE[key]
    try:
        chat = await bot.get_chat(f"@{key}")
        if chat.type == "private":
            USER_CACHE[key] = chat.id
            return chat.id
    except Exception:
        pass
    return None


# ============================================================
#  ХЕЛПЕРЫ ДЛЯ УПОМИНАНИЙ
# ============================================================

def _cp_offset(text: str, utf16_offset: int) -> int:
    """UTF-16 offset (из Telegram API) -> Python code point offset."""
    cp = 0
    u = 0
    for ch in text:
        if u >= utf16_offset:
            break
        cp += 1
        u += 2 if ord(ch) > 0xFFFF else 1
    return cp


def extract_mentions(raw: str, entities):
    """
    Возвращает (clean_text, target_user, target_username).

    clean_text       — raw без всех упоминаний
    target_user      — User, если нашли text_mention (упоминание без @)
    target_username  — "@username", если нашли обычный mention
    """
    if not entities:
        return raw, None, None

    all_mentions = []
    for ent in entities:
        if ent.type == "text_mention" and getattr(ent, "user", None):
            all_mentions.append(ent)
        elif ent.type == "mention":
            all_mentions.append(ent)

    if not all_mentions:
        return raw, None, None

    # Первое упоминание, которое НЕ сам бот
    target_ent = None
    for ent in all_mentions:
        if ent.type == "text_mention":
            if BOT_ID and ent.user.id == BOT_ID:
                continue
            target_ent = ent
            break
        else:
            uname = raw[
                _cp_offset(raw, ent.offset):
                _cp_offset(raw, ent.offset + ent.length)
            ]
            if BOT_USERNAME and uname.lstrip("@").lower() == BOT_USERNAME.lower():
                continue
            target_ent = ent
            break

    # Собираем clean без всех упоминаний
    parts = []
    last = 0
    for ent in sorted(all_mentions, key=lambda e: e.offset):
        s = _cp_offset(raw, ent.offset)
        e = _cp_offset(raw, ent.offset + ent.length)
        parts.append(raw[last:s])
        last = e
    parts.append(raw[last:])
    clean = "".join(parts)

    if target_ent is None:
        return clean, None, None

    if target_ent.type == "text_mention":
        return clean, target_ent.user, None

    uname = raw[
        _cp_offset(raw, target_ent.offset):
        _cp_offset(raw, target_ent.offset + target_ent.length)
    ]
    return clean, None, uname


# ============================================================
#  ЕДИНЫЙ ОБРАБОТЧИК
# ============================================================

@dp.message()
async def handle_all(message: types.Message):
    raw = message.text or ""
    if not raw.strip():
        return
        
    # кешируем автора и всех, кто упомянут в сообщении
    cache_user(message.from_user)
    if message.reply_to_message:
        cache_user(message.reply_to_message.from_user)
    for ent in (message.entities or []):
        if ent.type == "text_mention" and getattr(ent, "user", None):
            cache_user(ent.user)

    # /commands — везде
    first_word = raw.strip().split(maxsplit=1)[0].lower().split("@")[0]
    if first_word == "/commands":
        return await message.answer(COMMANDS_TEXT, parse_mode="HTML")
        
    # /panchan — везде
    if first_word == "/panchan":
        if not PANCHAN_GIFS:
            return await message.reply("База гифок с Панчаном пока пуста")
        gif_id = random.choice(PANCHAN_GIFS)
        return await message.answer_animation(
            animation=gif_id
        )

    # /komaru — везде
    if first_word == "/komaru":
        if not KOMARU_GIFS:
            return await message.reply("База гифок с Комару пока пуста")
        gif_id = random.choice(KOMARU_GIFS)
        return await message.answer_animation(
            animation=gif_id
        )
        
    # личка — приветствие
    if message.chat.type == "private":
        return await message.answer(WELCOME_TEXT, parse_mode="HTML")

    # ---- дальше только группы ----

    clean, mention_user, mention_username = extract_mentions(raw, message.entities)
    clean = clean.strip()
    if not clean:
        return

    parts = clean.split(maxsplit=1)
    command = parts[0].lower().split("@")[0]
    arg = parts[1].strip() if len(parts) > 1 else None

    # /start в группе — молчим
    if command == "/start":
        return

    # не наша команда — молчим
    if command not in (MUTE_TRIGGER, BAN_TRIGGER, UNMUTE_TRIGGER, UNBAN_TRIGGER):
        return

    # дальше только админ
    if not await is_admin(message):
        return await message.reply("Только админам, посторонним запрещено.")

    # ---- определяем цель ----
    target = None
    if mention_user:
        target = mention_user
    elif mention_username:
        uid = await resolve_username(mention_username)
        if uid is None:
            return await message.reply(
                f"Не могу найти {mention_username} в этом чате.\n"
                f"Пусть он напишет хоть одно сообщение, бот не видит его юзернейм."
            )
        try:
            member = await bot.get_chat_member(message.chat.id, uid)
            target = member.user
        except Exception:
            return await message.reply(
                f"{mention_username} не состоит в этом чате."
            )
    elif message.reply_to_message:
        target = message.reply_to_message.from_user

    # ---- если цели нет — подсказка ----
    if not target:
        hints = {
            MUTE_TRIGGER: (
                "Ответь на сообщение или упомяни @username того, кого хочешь замутить.\n"
                "Пример: `замолкни мощно @username`."
            ),
            BAN_TRIGGER: (
                "Ответь на сообщение или упомяни @username того, кого хочешь забанить.\n"
                "Пример: `банан ультра @username`."
            ),
            UNMUTE_TRIGGER: "Ответь на сообщение или упомяни @username того, кого хочешь размутить.",
            UNBAN_TRIGGER: "Ответь на сообщение или упомяни @username того, кого хочешь разбанить.",
        }
        return await message.reply(hints[command])

    if target.is_bot:
        return await message.reply("Ботов не трогаем.")
    if target.id == message.from_user.id:
        return await message.reply("Себя наказывать не нужно, кошки не одобряют мазохизм.")

    # ---- размолкни ----
    if command == UNMUTE_TRIGGER:
        try:
            await bot.restrict_chat_member(
                chat_id=message.chat.id,
                user_id=target.id,
                permissions=UNMUTE_PERMISSIONS,
            )
            return await message.answer(
                f"🔊 {target.full_name} снова может писать. кошки наблюдают."
            )
        except Exception as e:
            return await message.reply(f"Не смог размутить: {e}")

    # ---- разбанан ----
    if command == UNBAN_TRIGGER:
        try:
            await bot.unban_chat_member(message.chat.id, target.id)
            return await message.answer(
                f"🔓 {target.full_name} снова с нами. комару недовольна, но пусть привыкает."
            )
        except Exception as e:
            return await message.reply(f"Не смог разбанить: {e}")

    # ---- замолкни / банан ----
    level = "слабо"
    if arg:
        first = arg.split()[0].lower()
        if first in LEVELS:
            level = first
        elif not first.startswith("@"):
            return await message.reply(
                "Неизвестный уровень. Доступно: " + ", ".join(LEVELS.keys())
            )

    cfg = LEVELS[level]

    # мут
    if command == MUTE_TRIGGER:
        until_date = int(time.time()) + cfg["minutes"] * 60 if cfg["minutes"] else 0
        try:
            await bot.restrict_chat_member(
                chat_id=message.chat.id,
                user_id=target.id,
                permissions=ChatPermissions(can_send_messages=False),
                until_date=until_date,
            )
        except Exception as e:
            return await message.reply(f"Не смог выдать мут: {e}")

        phrase = random.choice(cfg["phrases"]).format(user=target.full_name)
        return await message.answer(
            f"🔇 {target.full_name} — <b>замолчал(а)</b> «{level}» ({cfg['label']}).\n{phrase}",
            parse_mode="HTML"
        )

    # бан
    until_date = int(time.time()) + cfg["ban_minutes"] * 60 if cfg["ban_minutes"] else 0
    try:
        await bot.ban_chat_member(
            chat_id=message.chat.id,
            user_id=target.id,
            until_date=until_date,
        )
    except Exception as e:
        return await message.reply(f"Не смог забанить: {e}")

    phrase = random.choice(cfg["ban_phrases"]).format(user=target.full_name)
    await message.answer(
        f"🍌 {target.full_name} — <b>забананился(ась)</b> «{level}» ({cfg['ban_label']}).\n{phrase}",
        parse_mode="HTML"
    )

# ============================================================
#  ЗАПУСК (WEBHOOK для Render)
# ============================================================

import logging
import sys

from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "my-secret-token")


async def on_startup(app: web.Application) -> None:      # ← ЗАМЕНИТЬ ТОЛЬКО ЭТУ ФУНКЦИЮ
    global BOT_ID, BOT_USERNAME
    me = await bot.me()
    BOT_ID = me.id
    BOT_USERNAME = me.username or ""
    print(f"Бот запущен: @{BOT_USERNAME}. Комару, Комуги и Кокоа на посту.")

    base_url = os.environ.get("RENDER_EXTERNAL_URL")
    if not base_url:
        raise RuntimeError("Переменная окружения RENDER_EXTERNAL_URL не установлена.")

    await bot.set_webhook(
        f"{base_url}{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET,
    )
    print(f"✅ Вебхук установлен: {base_url}{WEBHOOK_PATH}")


def main():                                              # ← ОСТАВИТЬ КАК БЫЛО
    app = web.Application()
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=WEBHOOK_SECRET,
    )
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)
    app.on_startup.append(on_startup)
    setup_application(app, dp, bot=bot)
    port = int(os.environ.get("PORT", 8080))
    print(f"Запуск веб-сервера на 0.0.0.0:{port}")
    web.run_app(app, host="0.0.0.0", port=port)


if __name__ == "__main__":                               # ← ОСТАВИТЬ КАК БЫЛО
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    main()
