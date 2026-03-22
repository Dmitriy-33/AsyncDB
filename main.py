import asyncio
from jsonplaceholder_requests import fetch_users_data, fetch_posts_data
from models import engine, Base, User, Post, get_session


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def add_users_to_db(users_data: list[dict]):
    async for session in get_session():
        try:
            users = []
            for user_data in users_data:
                user = User(
                    id=user_data["id"],
                    name=user_data["name"],
                    username=user_data["username"],
                    email=user_data["email"]
                )
                users.append(user)
                session.add(user)
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e


async def add_posts_to_db(posts_data: list[dict]):
    async for session in get_session():
        try:
            posts = []
            for post_data in posts_data:
                post = Post(
                    id=post_data["id"],
                    user_id=post_data["userId"],
                    title=post_data["title"],
                    body=post_data["body"]
                )
                posts.append(post)
                session.add(post)
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e


async def async_main():
    await create_tables()

    users_data, posts_data = await asyncio.gather(
        fetch_users_data(),
        fetch_posts_data(),
    )

    await asyncio.gather(
        add_users_to_db(users_data),
        add_posts_to_db(posts_data),
    )


def main():
    try:
        asyncio.run(async_main())
    finally:
        # Гарантированное закрытие движка
        asyncio.run(engine.dispose())


if __name__ == "__main__":
    main()