# Аппаратное ускорение
[English](../en/acceleration.md)

Источник: https://gregordinary.github.io/boot2deb/boards/h96-max-m9.html
Матрица: https://gregordinary.github.io/boot2deb/reference/support-matrix.html

По документации upstream, на эталонной плате 8/128 ГБ проверены Rocket (один NPU core, 594 МГц, INT8 convolution), Panfrost, H.264/HEVC decode и RGA. Готовый универсальный runtime Rocket для RK3576 не заявлен; mainline hardware encode и Vulkan отсутствуют. Это не результаты нашей платы 4/64 ГБ. Текущая матрица boot2deb указывает v7.3.8 и серии rk3576-fixes, rk3576-npu, rk3576-rga, rk3576-media; статус рецептов expected. Загруженный snapshot 7.2.9 отличается.

Порядок переноса: определить точный commit исходников Armbian, сравнить DTS и конфигурацию ядра, проверить зависимости питания/IOMMU/clock, проверить применимость патчей на отдельной ветке, собрать отдельный пакет ядра и сохранить исходный загрузочный вариант. Не менять напряжения или частоты и не копировать DTB вслепую. Проверить Rocket отдельно от vendor RKNPU2; ABI несовместимы. Не устанавливать патчи до аппаратной диагностики.

Команды: bash scripts/check-npu.sh; bash scripts/check-media.sh. Для медиасервера сначала direct play; транскодирование только после проверки декодера и энкодера отдельно. Для NPU сначала сравнение с CPU, затем измерение задержки и температуры.
