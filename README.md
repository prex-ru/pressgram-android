# Pressgram Android

Форк [Element X Android](https://github.com/element-hq/element-x-android/tree/ad56b01e4a2e5a8c3cfe1aa97c5aa0864c395338) на Kotlin и Matrix Rust SDK. Эта ветка предназначена для разработки. База — `26.03.4` (коммит `ad56b01e4a`), Matrix Rust SDK `26.03.24`. Перед выпуском нужна проверка обновлений upstream.

## Проверка исходников

```bash
bash tools/pressgram/verify-source.sh
git diff ad56b01e4a2e5a8c3cfe1aa97c5aa0864c395338 HEAD
```

Первая команда проверит хеш исходного дерева, покажет изменённые пути и завершится с ошибкой при отличиях в перечисленных в скрипте модулях. Среди них — Matrix, хранение сессий, шифрование, сетевой клиент, редактор сообщений, сведения о комнате и звонки. Вторая команда показывает полный diff, включая изменения сборки и выбора сервера. Проверять нужно исходники конкретного коммита, из которого собран пакет.

Для независимой проверки скомпилированного кода возьмите отдельную чистую копию Element X указанной ревизии. Сравнение использует одинаковый JDK 21 и Gradle Wrapper каждой копии.

```bash
git worktree add --detach ../element-x-reference ad56b01e4a2e5a8c3cfe1aa97c5aa0864c395338
python3 tools/pressgram/compare-release.py --upstream ../element-x-reference --build
```

Скрипт сравнивает полное содержимое каждого `.class` в 14 модулях **до оптимизации R8**. В пяти явно перечисленных классах допустимы только точные замены строк OAuth и `app_id` уведомлений. Остальные байты должны совпадать. Проверка отдельного APK или AAB: `python3 tools/pressgram/compare-release.py путь-к-пакету`. Она сверяет нативный `libmatrix_sdk_ffi.so` по каждой архитектуре с AAR, загруженным при сборке. Контрольная сумма AAR доступна в [Maven Central](https://repo.maven.apache.org/maven2/org/matrix/rustcomponents/sdk-android/26.03.24/sdk-android-26.03.24.aar.sha256).

## Что изменено

- Название, значок, цвета, русская локализация и сценарий входа через Pressgram ID (MAS). У Dev отдельный пакет `im.pgram.android.debug` и сервер `x.pgram.im`. В Release — `im.pgram.android` и `pgram.im`.
- Выбор сервера ограничен конфигурацией сборки. Активный источник `LocalCommunityRegistryService` не запрашивает удалённый каталог и не отправляет заявки. Тестовые приглашения работают только в unit-тестах.
- Используется штатный модуль аналитики `noop`. URL отправки отчётов об ошибках отключён. В сборке без Google предусмотрен стандартный UnifiedPush: при настройке доставки участвуют выбранный дистрибьютор и его шлюз. В `gplay` добавлен Firebase Messaging. Для FCM используется `https://push.pgram.im/_matrix/push/v1/notify`, идентификатор `im.pgram.android`.
- Статус сквозного шифрования зависит от комнаты. На `pgram.im` сквозное шифрование отключено сервером: сообщения доступны серверу. На `x.pgram.im` поддерживается E2EE. Предупреждения Element об отсутствии шифрования сохранены.

## Сборка

Нужны JDK 21, Android SDK Platform 36, Build Tools 35.0.0 и 36.0.0, Python 3.11+ для проверки APK. Используется Gradle Wrapper 9.2.1. Закрытые подмодули не нужны.

```bash
./gradlew :app:assembleFdroidDebug
python3 tools/pressgram/verify-apk.py app/build/outputs/apk/fdroid/debug/app-fdroid-arm64-v8a-debug.apk
```

`fdroidDebug` собирается без Firebase и ключей магазинов, с локальной debug-подписью. Для `:app:bundleGplayRelease` потребуется свой клиентский `app/src/gplayRelease/google-services.json` с пакетом `im.pgram.android`. Для `gplayDebug` нужен отдельный клиент с суффиксом `.debug`. Не добавляйте в проект сервисный аккаунт. `:app:assembleFdroidRelease` и `:app:bundleGplayRelease` оставляют результат без подписи.

В [публичной проверке](.github/workflows/pressgram-build.yml) указаны точные команды тестов. При успешном запуске сохраняются APK, SHA-256 и список отличий от upstream. Подпись debug создаётся на машине сборки. Совпадение исходников отдельных модулей не подтверждает идентичность произвольной магазинной сборки, поведение серверов или отсутствие всех сетевых обращений.

Лицензия и уведомления авторов: [LICENSE](LICENSE), [LICENSE-COMMERCIAL](LICENSE-COMMERCIAL), [AUTHORS.md](AUTHORS.md).
