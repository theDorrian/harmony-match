# Each section maps to one scoring dimension. A pipe separates translations.
DATA = """0Background|О себе
I enjoy familiar routines|Я люблю привычный распорядок
I like meeting new people|Я люблю новые знакомства
I need time alone every day|Мне нужно время наедине каждый день
:My story (optional)|Моя история (необязательно)
8Education & career|Учёба и работа
I enjoy continuous study|Я люблю постоянно учиться
Career growth is a priority|Карьерный рост для меня важен
I would change fields for better balance|Я сменю профессию ради баланса
#Ideal working days per week|Желаемое число рабочих дней в неделю
0Core values|Главные ценности
I value personal independence|Я ценю самостоятельность
Mutual respect guides my choices|Мой выбор основан на взаимном уважении
I prioritize community service|Для меня важна помощь обществу
^Rank your priorities|Расставьте приоритеты;Family|Семья;Growth|Развитие;Stability|Стабильность
5Family life|Семейная жизнь
I want regular family traditions|Я хочу семейных традиций
I enjoy hosting relatives|Я люблю принимать родных
I want a quiet home|Я хочу спокойствия дома
#Shared dinners per week|Совместных ужинов в неделю
1Marriage|Брак
I want a formal wedding|Я хочу официальную свадьбу
I prefer a long engagement|Я предпочитаю долгую помолвку
I would choose a small ceremony|Я предпочту скромную церемонию
I want regular relationship check-ins|Я хочу регулярно обсуждать наши отношения
5Children & parenting|Дети и воспитание
?=Do you want children?|Хотите ли вы детей?;Yes|Да;Unsure|Не знаю;No|Нет
?I would share parental leave|Я хочу разделить отпуск по уходу
?I prefer structured bedtimes|Я за режим сна для детей
?I would welcome help with childcare|Я буду рад помощи с детьми
0Worldview|Мировоззрение
?Shared beliefs matter to me|Мне важны общие убеждения
?Faith shapes my daily routine|Вера влияет на мой распорядок
?I enjoy discussing philosophy|Мне нравится обсуждать философию
?I celebrate religious holidays|Я отмечаю религиозные праздники
4Finances|Финансы
=Preferred budget|Желаемый бюджет;Shared|Общий;Shared plus personal|Общий и личный;Separate|Раздельный
!Your partner spends much of their personal budget on a hobby. Shared bills are covered. Your response?|Партнёр тратит большую часть личного бюджета на хобби. Общие счета оплачены. Ваша реакция?;Support|Поддержать;Discuss|Обсудить;Suggest saving|Предложить копить
I prefer saving before travel|Сначала накопления, потом путешествия
I enjoy tracking expenses|Мне нравится вести учёт расходов
9Hobbies|Увлечения
+Favorite activities|Любимые занятия;Technology|Технологии;Gaming|Игры;Anime|Аниме;Science|Наука;Hiking|Походы;Art|Искусство;Music|Музыка;Cooking|Кулинария
I enjoy learning hobbies together|Мне нравится вместе осваивать хобби
I like creative projects|Я люблю творческие проекты
#Evenings per week for hobbies|Вечеров в неделю для хобби
3Social life|Общение с друзьями
I prefer evenings at home|Я предпочитаю вечера дома
I enjoy large gatherings|Я люблю большие компании
I like spontaneous visits|Я люблю спонтанные визиты
=How often would you spend weekends together?|Как часто проводить выходные вместе?;Sometimes|Иногда;Most|Чаще всего;Always|Всегда
2Emotional needs|Эмоциональные потребности
?I appreciate verbal reassurance|Мне важны слова поддержки
?I need space when upset|Мне нужно побыть одному в трудный момент
?I share worries quickly|Я сразу делюсь переживаниями
?I prefer listening before advice|Я предпочитаю сначала выслушать
6Communication|Общение в паре
=Preferred daily contact|Повседневная связь;Calls|Звонки;Text|Переписка;In person|Лично
I enjoy deep conversations|Я люблю глубокие беседы
I like direct feedback|Мне нравится прямота
I like frequent updates|Мне важно часто быть на связи
6Conflict|Разногласия
!Both of you feel certain you are right. What next?|Оба уверены в своей правоте. Что дальше?;Pause|Пауза;Talk now|Обсудить сразу;Mediation|Посредник
I prefer resolving issues the same day|Я за решение споров в тот же день
I like writing thoughts down|Я люблю записывать мысли
I welcome a neutral perspective|Я ценю нейтральное мнение
7Boundaries|Личные границы
I need a private workspace|Мне нужно отдельное рабочее место
I prefer separate friendships|Я предпочитаю отдельный круг друзей
I keep devices private|Мои устройства личные
I ask before sharing photos|Я спрашиваю разрешения перед публикацией фото
7Exclusivity|Верность
?!Your partner regularly spends evenings gaming online with a friend of the opposite sex. How do you feel?|Партнёр часто играет по вечерам с другом противоположного пола онлайн. Ваши чувства?;Comfortable|Спокойно;Curious|Любопытство;Uneasy|Беспокойство
?Emotional exclusivity matters to me|Мне важна эмоциональная верность
?I prefer agreeing on online boundaries|Я хочу согласовать границы общения в сети
?I prefer discussing past relationships|Я предпочитаю обсуждать прошлые отношения
2Affection|Нежность
?Physical affection matters to me|Мне важна физическая нежность
?I like holding hands in public|Я люблю держаться за руки на людях
?I appreciate daily hugs|Я ценю ежедневные объятия
?I express love through small gestures|Я выражаю любовь маленькими знаками внимания
3Household|Домашние дела
!Both work full time. How should chores be divided?|Оба работают полный день. Как делить дела?;Rotate|По очереди;By preference|По желанию;By availability|По возможности
I prefer cooking together|Я люблю готовить вместе
I enjoy planning meals|Я люблю планировать меню
I tidy up daily|Я навожу порядок ежедневно
8Relocation|Переезд
!Your partner gets a job abroad. How would you approach moving?|Партнёр получил работу за рубежом. Как решать вопрос переезда?;Explore together|Изучить вместе;Try distance|Попробовать на расстоянии;Stay|Остаться
I would like to live in Europe|Я хочу жить в Европе
I like changing cities|Я люблю менять города
I want to live close to nature|Я хочу жить ближе к природе
5Extended family|Родственники
How much influence should relatives have over major household decisions?|Насколько родные должны влиять на важные семейные решения?
I enjoy holidays with relatives|Я люблю праздники с родными
I would share a home with parents|Я готов жить с родителями
#Weekly calls with relatives|Звонков родным в неделю
8Long-term plans|Планы на будущее
I set ambitious long-term goals|Я ставлю амбициозные цели
I want to start a business|Я хочу открыть своё дело
I prioritize home ownership|Мне важно собственное жильё
I want to travel regularly|Я хочу регулярно путешествовать"""


def catalog():
    out = []
    for line in DATA.splitlines():
        if line[0].isdigit():
            cat = line[1:]
            group = int(line[0])
            continue
        sensitive = line.startswith("?")
        line = line.lstrip("?")
        kind = dict(
            zip(":=+^#!", "text single multi rank number scenario".split())
        ).get(line[0], "scale")
        label, *options = line.lstrip(":=+^#!").split(";")
        out.append(
            dict(
                id=f"{len(out):02}",
                category=f"{len(out) // 4:02}",
                label=cat,
                group=group,
                prompt=label,
                kind=kind,
                sensitive=sensitive,
                options=options,
            )
        )
    return out
