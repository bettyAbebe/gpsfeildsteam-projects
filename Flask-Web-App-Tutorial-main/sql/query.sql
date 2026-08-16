-- DELETE FROM user WHERE credential_level='user';

-- ALTER TABLE user 
-- ADD last_name VARCHAR(150) NULL;

-- INSERT INTO user (credential_level, last_name)
-- VALUES ('admin', 'Abebe')
-- WHERE email='bethelyeyesus@gmail.com';

-- UPDATE user
-- SET credential_level = 'admin', last_name= 'Abebe'
-- WHERE id = 1;



-- SELECT *
-- FROM meetings;

-- UPDATE meetings
-- SET date = '2023-07-04'
-- WHERE id = 5;

-- DELETE FROM meetings WHERE id=5;


-- SELECT *
-- FROM teaching_meetings;

-- DELETE FROM teaching_meetings WHERE id=2;


-- PRAGMA database_list
-- .tables
-- DROP TABLE programs_responsibility;

-- .tables

-- SELECT *
-- FROM documents;

-- DROP TABLE literatures;

-- .tables

-- SELECT *
-- FROM programs_responsibility;

-- SELECT *
-- FROM Literatures;

-- UPDATE Literatures
-- SET type = 'Poem'
-- WHERE id = 2;

-- SELECT 
--     meetings
-- FROM
--     dba_tables;

-- ALTER TABLE Meetings
-- ADD date VARCHAR(150) NULL;

-- DROP TABLE Meetings;


-- SELECT *
-- FROM user;

-- UPDATE user
-- SET credential_level = 'admin'
-- WHERE id = 1;

-- DROP TABLE user;


-- SELECT *
-- FROM meetings;
	

-- UPDATE meetings
-- SET date = '2023-03-03'
-- WHERE id = 4;

-- SELECT *
-- FROM rehearsal_meetings;

-- UPDATE rehearsal_meetings
-- SET content = 'This rehearsal was programmed to prepare for March Super Sunday, rehears Gehad(Drama).'
-- WHERE id = 1;

-- DROP TABLE rehearsal_meetings;

-- SELECT *
-- FROM leaders_meetings;

-- DROP TABLE leaders_meetings;


-- SELECT *
-- FROM teaching_meetings;


-- SELECT *
-- FROM members;

-- INSERT INTO members (first_name, last_name, position,membership)
-- VALUES 
-- 	('Ashenafi', 'Tefera', 'Director', 'Full time'),
--     ('Betel', 'Abebe', 'Section Leader', 'Full time'),
--     ('Betelihem', 'Tilahun', 'Member', 'Associate'),
--     ('Efrem', 'Demeke', 'Member', 'Full time'),
--     ('Medan', 'Demeke', 'Section Leader', 'Full time'),
--     ('Senna', 'Solomon', 'Member', 'Full time'),
--     ('Tihut', 'Tekalign', 'Member', 'Full time'),
--     ('Tinsae', 'Wubneh', 'Coordinator', 'Associate'),
--     ('Tsega', 'Biru', 'Member', 'Associate'),
--     ('Zekariyas', 'Werku', 'Member', 'Full time');



-- UPDATE members
-- SET last_name = 'Babich'
-- WHERE id = 4;


-- SELECT *
-- FROM programs;


-- SELECT *
-- FROM programs_responsibility;

-- DROP TABLE programs_responsibility;

-- .tables

-- https://drive.google.com/file/d/bc1qre8jdw2azrg6tf49wmp652w00xltddxmpk98xp/view?usp=sharing



-- SELECT *
-- FROM literatures;

-- UPDATE literatures
-- SET link = 'https://drive.google.com/file/d/1GnZFVZpX5RhNc84jmHi5XJo9XoUXNRGz/view?usp=sharing'
-- WHERE id = 6;



-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 2;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 3;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 4;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 5;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 6;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 7;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 8;

-- UPDATE members
-- SET status = 'Serving at full capacity '
-- WHERE id = 9;

-- UPDATE members
-- SET status = 'On a disciplinary suspension'
-- WHERE id = 10;

-- ALTER TABLE members
-- ADD status varchar(150);



-- SELECT *
-- FROM Members;

-- UPDATE members
-- SET status = 'Moved to another responsibility'
-- WHERE id = 1;

-- INSERT INTO Members (id, first_name, last_name, position,membership,jioned_date,status)
-- VALUES 
-- 	(11, 'Eyasu', 'Tefera', 'Director', 'Full time',NULL,'Serving at full capacity ')

-- INSERT INTO Members
-- VALUES (11, 'Eyasu', 'Tefera', 'Director', 'Full time',NULL,'Serving at full capacity ');


-- ALTER TABLE documents
-- ADD month_year varchar(150);

-- DROP TABLE documents;

-- .tables

-- SELECT *
-- FROM enumerators;

-- DROP TABLE enumerators;

-- DROP TABLE coordinators;

-- SELECT *
-- FROM supervisors;

-- DROP TABLE evaluation_enums;
-- DROP TABLE teams;

-- SELECT *
-- FROM teams;


-- SELECT *
-- FROM project;

-- DROP TABLE project;

-- UPDATE project
-- SET project_name = 'CRS Effectiveness'
-- WHERE id = 6;

-- UPDATE project
-- SET enumerators = ''
-- WHERE id = 6;


-- SELECT *
-- FROM teams;

-- DROP TABLE teams;




.tables

-- SELECT *
-- FROM user;


-- SELECT *
-- FROM user;