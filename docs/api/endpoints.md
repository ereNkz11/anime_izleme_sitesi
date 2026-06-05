# Backend Endpoint Listesi

Base URL: `/api/v1`

## Health

- `GET /health`

## Auth

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `PUT /auth/me/avatar`

## Users

- `GET /users/me`
- `PUT /users/me/avatar`

## Anime / Genre

- `GET /anime`
- `GET /anime/{slug}`
- `POST /anime` (admin, content_manager)
- `PUT /anime/{anime_id}` (admin, content_manager)
- `DELETE /anime/{anime_id}` (admin, content_manager)
- `GET /genres`
- `POST /genres` (admin, content_manager)
- `PUT /genres/{genre_id}` (admin, content_manager)
- `DELETE /genres/{genre_id}` (admin, content_manager)

## Seasons / Episodes

- `GET /anime/{anime_id}/seasons`
- `POST /seasons` (admin, content_manager)
- `GET /episodes/latest`
- `GET /seasons/{season_id}/episodes`
- `GET /episodes/{episode_id}`
- `GET /episodes/{episode_id}/stream`
	- Premium bölümde: giriş + aktif abonelik zorunlu (`401/403`)
- `POST /episodes` (admin, content_manager)

## Favorites

- `GET /favorites/me`
- `POST /favorites/{anime_id}`
- `DELETE /favorites/{anime_id}`

## Custom Lists

- `GET /lists/me`
- `POST /lists`
- `PUT /lists/{list_id}`
- `DELETE /lists/{list_id}`
- `POST /lists/{list_id}/items`
- `DELETE /lists/{list_id}/items/{item_id}`

## Reviews

- `GET /reviews/anime/{anime_id}` (public, yalnızca approved)
- `POST /reviews/{anime_id}`
- `PUT /reviews/{review_id}`
- `DELETE /reviews/{review_id}`

## Ratings

- `POST /ratings/{anime_id}`
- `GET /ratings/anime/{anime_id}`

## Watch History

- `GET /history/me`
- `GET /history/episodes/{episode_id}`
- `POST /history/episodes/{episode_id}`

## Subscriptions

- `GET /subscriptions/me`
- `POST /subscriptions/mock-buy`

## Admin

- `GET /admin/dashboard`
	- Genişletilmiş metrikler: aktif kullanıcı (7g), izleme dakikası (7g), günlük seri metrikler, en çok yorumlanan anime
- `GET /admin/users`
- `PUT /admin/users/{user_id}/role`
- `PUT /admin/users/{user_id}/status`
- `DELETE /admin/users/{user_id}`
- `GET /admin/comments`
- `PUT /admin/comments/{comment_id}/status`
- `GET /admin/subscriptions`
