import json
import uuid
from datetime import datetime

from aiohttp import web


async def create_app():
    app = web.Application()
    # Хранилище объявлений: словарь {id: объявление}
    app["ads"] = {}

    def validate(data):
        """Проверяем, что в запросе есть заголовок, описание и владелец."""
        if not data:
            return "Пустой запрос: нужен JSON"
        missing = [field for field in ("title", "description", "owner") if not data.get(field)]
        if missing:
            return f"Отсутствуют поля: {', '.join(missing)}"
        return None

    async def get_ads(request):
        """Список всех объявлений."""
        return web.json_response(list(request.app["ads"].values()), dumps=DUMPS)

    async def create_ad(request):
        """Создание объявления."""
        try:
            data = await request.json()
        except (json.JSONDecodeError, UnicodeDecodeError):
            return web.json_response({"error": "Пустой запрос: нужен JSON"}, status=400, dumps=DUMPS)

        error = validate(data)
        if error:
            return web.json_response({"error": error}, status=400, dumps=DUMPS)

        ad_id = str(uuid.uuid4())
        ad = {
            "id": ad_id,
            "title": data["title"],
            "description": data["description"],
            "owner": data["owner"],
            "creation_date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        }
        request.app["ads"][ad_id] = ad
        return web.json_response(ad, status=201, dumps=DUMPS)

    async def get_ad(request):
        """Получение одного объявления."""
        ad_id = request.match_info["ad_id"]
        ad = request.app["ads"].get(ad_id)
        if not ad:
            return web.json_response({"error": "Объявление не найдено"}, status=404, dumps=DUMPS)
        return web.json_response(ad, dumps=DUMPS)

    async def update_ad(request):
        """Редактирование объявления."""
        ad_id = request.match_info["ad_id"]
        ad = request.app["ads"].get(ad_id)
        if not ad:
            return web.json_response({"error": "Объявление не найдено"}, status=404, dumps=DUMPS)

        try:
            data = await request.json()
        except (json.JSONDecodeError, UnicodeDecodeError):
            return web.json_response({"error": "Пустой запрос: нужен JSON"}, status=400, dumps=DUMPS)

        for field in ("title", "description", "owner"):
            if field in data and data[field]:
                ad[field] = data[field]
        return web.json_response(ad, dumps=DUMPS)

    async def delete_ad(request):
        """Удаление объявления."""
        ad_id = request.match_info["ad_id"]
        if ad_id not in request.app["ads"]:
            return web.json_response({"error": "Объявление не найдено"}, status=404, dumps=DUMPS)
        del request.app["ads"][ad_id]
        return web.json_response({"message": "Объявление удалено"}, dumps=DUMPS)

    app.router.add_get("/ads", get_ads)
    app.router.add_post("/ads", create_ad)
    app.router.add_get("/ads/{ad_id}", get_ad)
    app.router.add_put("/ads/{ad_id}", update_ad)
    app.router.add_delete("/ads/{ad_id}", delete_ad)

    return app


DUMPS = lambda data: json.dumps(data, ensure_ascii=False)

if __name__ == "__main__":
    web.run_app(create_app(), host="127.0.0.1", port=5000)
