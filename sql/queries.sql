-- 01. Новые заявки с высоким приоритетом
SELECT id, title FROM tickets WHERE status = 'new' AND priority = 'high';
-- 02. Заявки начиная с выбранной даты
SELECT id, title, created_at FROM tickets WHERE created_at >= '2026-09-15'
ORDER BY created_at, id;
-- 03. Карточки с именами назначенных исполнителей
SELECT t.id, t.title, s.name AS specialist FROM tickets AS t
LEFT JOIN specialists AS s ON s.id = t.assigned_to ORDER BY t.id;
-- 04. Каталог по специализациям
SELECT s.name, c.name AS category FROM specialists AS s
JOIN specialist_categories AS sc ON sc.specialist_id = s.id
JOIN categories AS c ON c.code = sc.category_code ORDER BY s.name, c.code;
-- 05. Общие показатели по влиянию
SELECT COUNT(*) AS total, AVG(affected_users) AS average_users,
       MAX(affected_users) AS maximum_users FROM tickets;
-- 06. Статистика по статусам
SELECT status, COUNT(*) AS total FROM tickets GROUP BY status ORDER BY status;
-- 07. Категории с двумя и более обращениями
SELECT category, COUNT(*) AS total FROM tickets
GROUP BY category HAVING COUNT(*) >= 2 ORDER BY total DESC, category;
-- 08. Активная нагрузка каждого специалиста
SELECT s.id, s.name, COUNT(t.id) AS active, s.max_active FROM specialists AS s
LEFT JOIN tickets AS t ON t.assigned_to = s.id AND t.status = 'in_progress'
GROUP BY s.id ORDER BY active DESC, s.id;
-- 09. Доступные специалисты по сети
SELECT s.id, s.name, s.max_active - COUNT(t.id) AS free_slots FROM specialists AS s
JOIN specialist_categories AS sc ON sc.specialist_id = s.id
LEFT JOIN tickets AS t ON t.assigned_to = s.id AND t.status = 'in_progress'
WHERE sc.category_code = 'network'
GROUP BY s.id HAVING COUNT(t.id) < s.max_active ORDER BY free_slots DESC, s.id;
-- 10. Вторая страница срочных заявок
SELECT id, title, created_at FROM tickets WHERE priority = 'high'
ORDER BY created_at DESC, id DESC LIMIT 3 OFFSET 3;
-- 11. Приоритеты активных обращений
SELECT priority, SUM(affected_users) AS affected FROM tickets
WHERE status IN ('new', 'in_progress') GROUP BY priority ORDER BY affected DESC;
-- 12. Специалисты, которым ещё не назначали заявки
SELECT s.id, s.name FROM specialists AS s WHERE NOT EXISTS (
    SELECT 1 FROM tickets AS t WHERE t.assigned_to = s.id
) ORDER BY s.id;
