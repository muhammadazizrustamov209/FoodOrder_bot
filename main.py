
from aiogram import Bot, Dispatcher
from handlers import user_router, admin_router
import asyncio
from database import create_tables

BOT_TOKEN="8313773079:AAHh0uiSM-GfYHc4zXPmRZGr-WYqqUs0Xek"
bot=Bot(token=BOT_TOKEN)

dp=Dispatcher()



async def on_startup():
     dp.include_router(user_router)
     dp.include_router(admin_router)
     create_tables()
     print("ISHGA TUSHDI")
     await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(on_startup())
