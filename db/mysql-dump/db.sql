-- MySQL dump 10.13  Distrib 8.0.34, for Linux (aarch64)
--
-- Host: localhost    Database: db
-- ------------------------------------------------------
-- Server version	8.0.34

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `actstream_action`
--

DROP TABLE IF EXISTS `actstream_action`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `actstream_action` (
  `id` int NOT NULL AUTO_INCREMENT,
  `actor_object_id` varchar(255) NOT NULL,
  `verb` varchar(255) NOT NULL,
  `description` longtext,
  `target_object_id` varchar(255) DEFAULT NULL,
  `action_object_object_id` varchar(255) DEFAULT NULL,
  `timestamp` datetime(6) NOT NULL,
  `public` tinyint(1) NOT NULL,
  `action_object_content_type_id` int DEFAULT NULL,
  `actor_content_type_id` int NOT NULL,
  `target_content_type_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `actstream_action_action_object_conten_ee623c15_fk_django_co` (`action_object_content_type_id`),
  KEY `actstream_action_actor_content_type_i_d5e5ec2a_fk_django_co` (`actor_content_type_id`),
  KEY `actstream_action_target_content_type__187fa164_fk_django_co` (`target_content_type_id`),
  KEY `actstream_action_actor_object_id_72ef0cfa` (`actor_object_id`),
  KEY `actstream_action_verb_83f768b7` (`verb`),
  KEY `actstream_action_target_object_id_e080d801` (`target_object_id`),
  KEY `actstream_action_action_object_object_id_6433bdf7` (`action_object_object_id`),
  KEY `actstream_action_timestamp_a23fe3ae` (`timestamp`),
  KEY `actstream_action_public_ac0653e9` (`public`),
  CONSTRAINT `actstream_action_action_object_conten_ee623c15_fk_django_co` FOREIGN KEY (`action_object_content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `actstream_action_actor_content_type_i_d5e5ec2a_fk_django_co` FOREIGN KEY (`actor_content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `actstream_action_target_content_type__187fa164_fk_django_co` FOREIGN KEY (`target_content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=165 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `actstream_action`
--

LOCK TABLES `actstream_action` WRITE;
/*!40000 ALTER TABLE `actstream_action` DISABLE KEYS */;
INSERT INTO `actstream_action` VALUES (1,'1','created client',NULL,'2',NULL,'2022-11-21 21:39:56.477553',1,NULL,4,5),(2,'1','created doctor',NULL,'1',NULL,'2022-11-22 07:02:29.536570',1,NULL,4,6),(3,'1','created test',NULL,'2','1','2022-11-22 07:10:20.217962',1,7,4,5),(4,'1','created test',NULL,'2','2','2022-11-22 10:49:05.650765',1,7,4,5),(5,'1','updated client',NULL,'2',NULL,'2024-02-01 12:26:08.451241',1,NULL,4,5),(6,'1','logged out',NULL,NULL,NULL,'2024-02-01 12:27:44.784531',1,NULL,4,NULL),(7,'1','logged in',NULL,NULL,NULL,'2024-02-01 12:27:46.401497',1,NULL,4,NULL),(8,'1','logged out',NULL,NULL,NULL,'2024-02-01 12:31:13.146343',1,NULL,4,NULL),(9,'1','logged in',NULL,NULL,NULL,'2024-02-01 12:31:41.985631',1,NULL,4,NULL),(10,'1','updated client',NULL,'2',NULL,'2024-02-01 12:45:44.214786',1,NULL,4,5),(11,'1','approved client',NULL,'2',NULL,'2024-02-01 12:49:55.300262',1,NULL,4,5),(12,'1','updated client',NULL,'2',NULL,'2024-02-01 13:05:27.975565',1,NULL,4,5),(13,'1','updated client',NULL,'2',NULL,'2024-02-01 13:06:49.746964',1,NULL,4,5),(14,'1','updated client',NULL,'2',NULL,'2024-02-01 13:07:25.371238',1,NULL,4,5),(15,'1','approved client',NULL,'2',NULL,'2024-02-01 13:11:39.092122',1,NULL,4,5),(16,'1','updated client',NULL,'2',NULL,'2024-02-01 13:43:31.649327',1,NULL,4,5),(17,'1','approved client',NULL,'2',NULL,'2024-02-01 13:45:17.324625',1,NULL,4,5),(18,'1','updated client',NULL,'2',NULL,'2024-02-01 13:55:34.000435',1,NULL,4,5),(19,'1','approved client',NULL,'2',NULL,'2024-02-01 13:57:09.721632',1,NULL,4,5),(20,'1','updated client',NULL,'2',NULL,'2024-02-01 14:00:35.033781',1,NULL,4,5),(21,'1','approved client',NULL,'2',NULL,'2024-02-01 14:00:48.362308',1,NULL,4,5),(22,'1','updated client',NULL,'2',NULL,'2024-02-01 14:02:36.725802',1,NULL,4,5),(23,'1','approved client',NULL,'2',NULL,'2024-02-01 14:02:47.427309',1,NULL,4,5),(26,'1','updated client',NULL,'2',NULL,'2024-02-01 14:09:40.209515',1,NULL,4,5),(27,'1','approved client',NULL,'2',NULL,'2024-02-01 14:10:32.546689',1,NULL,4,5),(28,'1','updated client',NULL,'2',NULL,'2024-02-01 14:10:42.929826',1,NULL,4,5),(29,'1','updated client',NULL,'2',NULL,'2024-02-01 14:11:14.779652',1,NULL,4,5),(30,'1','approved client',NULL,'2',NULL,'2024-02-01 14:11:24.906522',1,NULL,4,5),(31,'1','updated client',NULL,'2',NULL,'2024-02-01 14:14:04.411975',1,NULL,4,5),(32,'1','updated client',NULL,'2',NULL,'2024-02-01 14:14:28.015362',1,NULL,4,5),(33,'1','updated client',NULL,'2',NULL,'2024-02-01 14:15:32.804417',1,NULL,4,5),(34,'1','updated client',NULL,'2',NULL,'2024-02-01 14:16:06.608944',1,NULL,4,5),(35,'1','approved client',NULL,'2',NULL,'2024-02-01 14:17:35.334427',1,NULL,4,5),(40,'1','updated client',NULL,'2',NULL,'2024-02-01 14:19:35.943549',1,NULL,4,5),(41,'1','updated client',NULL,'2',NULL,'2024-02-01 14:19:51.029160',1,NULL,4,5),(42,'1','updated client',NULL,'2',NULL,'2024-02-01 14:20:11.851492',1,NULL,4,5),(43,'1','updated client',NULL,'2',NULL,'2024-02-01 14:21:57.879749',1,NULL,4,5),(44,'1','updated client',NULL,'2',NULL,'2024-02-01 14:22:06.370155',1,NULL,4,5),(45,'1','approved client',NULL,'2',NULL,'2024-02-01 14:22:17.445095',1,NULL,4,5),(46,'1','updated client',NULL,'2',NULL,'2024-02-01 14:27:29.853507',1,NULL,4,5),(47,'1','approved client',NULL,'2',NULL,'2024-02-01 14:27:49.222391',1,NULL,4,5),(48,'1','updated client',NULL,'2',NULL,'2024-02-01 14:28:00.120637',1,NULL,4,5),(49,'1','approved client',NULL,'2',NULL,'2024-02-01 14:28:12.289965',1,NULL,4,5),(50,'1','updated client',NULL,'2',NULL,'2024-02-01 14:32:57.021847',1,NULL,4,5),(51,'1','updated client',NULL,'2',NULL,'2024-02-01 14:33:07.796684',1,NULL,4,5),(52,'1','approved client',NULL,'2',NULL,'2024-02-01 14:33:18.913707',1,NULL,4,5),(53,'1','updated client',NULL,'2',NULL,'2024-02-01 14:33:27.294849',1,NULL,4,5),(54,'1','updated client',NULL,'2',NULL,'2024-02-01 14:34:34.729835',1,NULL,4,5),(55,'1','approved client',NULL,'2',NULL,'2024-02-01 14:34:44.569670',1,NULL,4,5),(56,'1','updated client',NULL,'2',NULL,'2024-02-01 14:34:55.443440',1,NULL,4,5),(57,'1','approved client',NULL,'2',NULL,'2024-02-01 14:36:30.506340',1,NULL,4,5),(58,'1','updated client',NULL,'2',NULL,'2024-02-01 14:36:41.035578',1,NULL,4,5),(59,'1','approved client',NULL,'2',NULL,'2024-02-01 14:36:50.832488',1,NULL,4,5),(60,'1','updated client',NULL,'2',NULL,'2024-02-01 14:37:01.336670',1,NULL,4,5),(61,'1','updated client',NULL,'2',NULL,'2024-02-01 14:39:27.810843',1,NULL,4,5),(62,'1','updated client',NULL,'2',NULL,'2024-02-01 14:39:56.014693',1,NULL,4,5),(63,'1','approved client',NULL,'2',NULL,'2024-02-01 14:40:52.582301',1,NULL,4,5),(67,'1','updated client',NULL,'2',NULL,'2024-02-01 14:49:03.677740',1,NULL,4,5),(68,'1','approved client',NULL,'2',NULL,'2024-02-01 14:49:45.833871',1,NULL,4,5),(69,'1','updated client',NULL,'2',NULL,'2024-02-01 14:50:19.928908',1,NULL,4,5),(70,'1','approved client',NULL,'2',NULL,'2024-02-01 14:50:27.938878',1,NULL,4,5),(71,'1','updated client',NULL,'2',NULL,'2024-02-01 14:50:38.711636',1,NULL,4,5),(72,'1','approved client',NULL,'2',NULL,'2024-02-01 14:51:05.760379',1,NULL,4,5),(74,'1','updated client',NULL,'2',NULL,'2024-02-01 14:53:06.061788',1,NULL,4,5),(75,'1','updated client',NULL,'2',NULL,'2024-02-01 14:54:48.776082',1,NULL,4,5),(76,'1','approved client',NULL,'2',NULL,'2024-02-01 14:54:58.378618',1,NULL,4,5),(77,'1','updated client',NULL,'2',NULL,'2024-02-01 14:55:12.369585',1,NULL,4,5),(78,'1','approved client',NULL,'2',NULL,'2024-02-01 15:00:48.544701',1,NULL,4,5),(79,'1','updated client',NULL,'2',NULL,'2024-02-01 15:01:00.540526',1,NULL,4,5),(80,'1','approved client',NULL,'2',NULL,'2024-02-01 15:01:56.110281',1,NULL,4,5),(81,'1','updated client',NULL,'2',NULL,'2024-02-01 15:04:00.778698',1,NULL,4,5),(82,'1','approved client',NULL,'2',NULL,'2024-02-01 15:07:01.358099',1,NULL,4,5),(83,'1','updated client',NULL,'2',NULL,'2024-02-01 15:09:47.280109',1,NULL,4,5),(84,'1','approved client',NULL,'2',NULL,'2024-02-01 15:11:16.475186',1,NULL,4,5),(86,'1','updated client',NULL,'2',NULL,'2024-02-01 15:15:46.097994',1,NULL,4,5),(87,'1','updated client',NULL,'2',NULL,'2024-02-01 15:25:19.034425',1,NULL,4,5),(88,'1','approved client',NULL,'2',NULL,'2024-02-01 15:25:43.506610',1,NULL,4,5),(89,'1','updated client',NULL,'2',NULL,'2024-02-01 15:25:54.268025',1,NULL,4,5),(90,'1','approved client',NULL,'2',NULL,'2024-02-01 15:27:02.268946',1,NULL,4,5),(91,'1','updated client',NULL,'2',NULL,'2024-02-01 15:27:14.393865',1,NULL,4,5),(92,'1','approved client',NULL,'2',NULL,'2024-02-01 15:27:28.202009',1,NULL,4,5),(93,'1','updated client',NULL,'2',NULL,'2024-02-01 15:27:37.178118',1,NULL,4,5),(94,'1','reject client',NULL,'2',NULL,'2024-02-01 15:27:45.990428',1,NULL,4,5),(95,'1','updated client',NULL,'2',NULL,'2024-02-01 15:32:55.905551',1,NULL,4,5),(96,'1','approved client',NULL,'2',NULL,'2024-02-01 15:33:09.378222',1,NULL,4,5),(97,'1','updated client',NULL,'2',NULL,'2024-02-01 15:33:23.369218',1,NULL,4,5),(98,'1','updated client',NULL,'2',NULL,'2024-02-01 15:34:46.732231',1,NULL,4,5),(99,'1','approved client',NULL,'2',NULL,'2024-02-01 15:34:53.454932',1,NULL,4,5),(100,'1','updated client',NULL,'2',NULL,'2024-02-01 15:35:06.920708',1,NULL,4,5),(101,'1','reject client',NULL,'2',NULL,'2024-02-01 15:39:08.891749',1,NULL,4,5),(102,'1','updated client',NULL,'2',NULL,'2024-02-01 15:39:20.296794',1,NULL,4,5),(103,'1','approved client',NULL,'2',NULL,'2024-02-01 15:39:28.776355',1,NULL,4,5),(104,'1','updated client',NULL,'2',NULL,'2024-02-01 15:39:38.634616',1,NULL,4,5),(105,'1','approved client',NULL,'2',NULL,'2024-02-04 13:51:44.100561',1,NULL,4,5),(106,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:33:49.902296',1,NULL,4,5),(107,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:38:10.310027',1,NULL,4,5),(108,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:38:41.434275',1,NULL,4,5),(109,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:39:40.103719',1,NULL,4,5),(110,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:39:58.325257',1,NULL,4,5),(111,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:43:17.355805',1,NULL,4,5),(112,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:43:57.613159',1,NULL,4,5),(113,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:47:10.418209',1,NULL,4,5),(114,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:47:49.828869',1,NULL,4,5),(115,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:48:13.155338',1,NULL,4,5),(116,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:48:49.176082',1,NULL,4,5),(117,'1','adding client height',NULL,'2',NULL,'2024-02-04 14:59:17.508557',1,NULL,4,5),(118,'1','created client',NULL,'3',NULL,'2024-02-04 15:03:26.422973',1,NULL,4,5),(119,'1','updated client',NULL,'3',NULL,'2024-02-04 15:44:13.411071',1,NULL,4,5),(120,'1','updated client',NULL,'3',NULL,'2024-02-04 15:45:30.178599',1,NULL,4,5),(121,'1','approved client',NULL,'3',NULL,'2024-02-04 15:45:51.057996',1,NULL,4,5),(122,'1','adding client height',NULL,'3',NULL,'2024-02-04 15:55:35.221820',1,NULL,4,5),(123,'1','adding client height',NULL,'3',NULL,'2024-02-04 16:00:14.869894',1,NULL,4,5),(124,'1','adding client height',NULL,'2',NULL,'2024-02-04 16:01:15.916574',1,NULL,4,5),(133,'1','adding client height',NULL,'3',NULL,'2024-02-04 16:32:13.355824',1,NULL,4,5),(134,'1','adding client height',NULL,'2',NULL,'2024-02-04 16:40:21.456453',1,NULL,4,5),(135,'1','adding client height',NULL,'3',NULL,'2024-02-04 16:41:19.771932',1,NULL,4,5),(136,'1','logged in',NULL,NULL,NULL,'2024-02-04 19:31:15.944736',1,NULL,4,NULL),(137,'1','adding client height',NULL,'2',NULL,'2024-02-04 19:35:14.208670',1,NULL,4,5),(138,'1','logged in',NULL,NULL,NULL,'2024-02-08 14:53:19.911260',1,NULL,4,NULL),(139,'3','logged out',NULL,NULL,NULL,'2024-02-08 14:57:02.170326',1,NULL,4,NULL),(140,'3','logged in',NULL,NULL,NULL,'2024-02-08 14:57:03.574517',1,NULL,4,NULL),(144,'1','logged in',NULL,NULL,NULL,'2024-02-09 13:30:56.031301',1,NULL,4,NULL),(145,'3','logged in',NULL,NULL,NULL,'2024-02-09 13:35:14.371434',1,NULL,4,NULL),(146,'3','logged in',NULL,NULL,NULL,'2024-02-09 13:35:21.679059',1,NULL,4,NULL),(147,'3','created user',NULL,'4',NULL,'2024-02-21 22:38:54.802379',1,NULL,4,4),(148,'3','logged out',NULL,NULL,NULL,'2024-02-21 22:39:07.008983',1,NULL,4,NULL),(149,'4','logged out',NULL,NULL,NULL,'2024-02-21 22:45:40.150259',1,NULL,4,NULL),(150,'4','logged in',NULL,NULL,NULL,'2024-02-21 22:46:05.243767',1,NULL,4,NULL),(158,'4','logged out',NULL,NULL,NULL,'2024-02-21 23:32:42.145328',1,NULL,4,NULL),(159,'3','logged in',NULL,NULL,NULL,'2024-02-21 23:32:47.096663',1,NULL,4,NULL),(161,'3','logged in',NULL,NULL,NULL,'2024-02-22 18:42:11.283944',1,NULL,4,NULL),(162,'3','logged out',NULL,NULL,NULL,'2024-02-27 21:51:31.465149',1,NULL,4,NULL),(163,'3','logged in',NULL,NULL,NULL,'2024-02-27 21:51:33.233533',1,NULL,4,NULL),(164,'3','created user',NULL,'5',NULL,'2024-02-27 22:16:34.224028',1,NULL,4,4);
/*!40000 ALTER TABLE `actstream_action` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `actstream_follow`
--

DROP TABLE IF EXISTS `actstream_follow`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `actstream_follow` (
  `id` int NOT NULL AUTO_INCREMENT,
  `object_id` varchar(255) NOT NULL,
  `actor_only` tinyint(1) NOT NULL,
  `started` datetime(6) NOT NULL,
  `content_type_id` int NOT NULL,
  `user_id` bigint NOT NULL,
  `flag` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `actstream_follow_user_id_content_type_id__b3632d76_uniq` (`user_id`,`content_type_id`,`object_id`,`flag`),
  KEY `actstream_follow_content_type_id_ba287eb9_fk_django_co` (`content_type_id`),
  KEY `actstream_follow_object_id_d790e00d` (`object_id`),
  KEY `actstream_follow_started_254c63bd` (`started`),
  KEY `actstream_follow_user_id_e9d4e1ff` (`user_id`),
  KEY `actstream_follow_flag_0e741c24` (`flag`),
  CONSTRAINT `actstream_follow_content_type_id_ba287eb9_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `actstream_follow_user_id_e9d4e1ff_fk_main_site_user_id` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `actstream_follow`
--

LOCK TABLES `actstream_follow` WRITE;
/*!40000 ALTER TABLE `actstream_follow` DISABLE KEYS */;
/*!40000 ALTER TABLE `actstream_follow` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=77 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add permission',1,'add_permission'),(2,'Can change permission',1,'change_permission'),(3,'Can delete permission',1,'delete_permission'),(4,'Can view permission',1,'view_permission'),(5,'Can add group',2,'add_group'),(6,'Can change group',2,'change_group'),(7,'Can delete group',2,'delete_group'),(8,'Can view group',2,'view_group'),(9,'Can add content type',3,'add_contenttype'),(10,'Can change content type',3,'change_contenttype'),(11,'Can delete content type',3,'delete_contenttype'),(12,'Can view content type',3,'view_contenttype'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add client',5,'add_client'),(18,'Can change client',5,'change_client'),(19,'Can delete client',5,'delete_client'),(20,'Can view client',5,'view_client'),(21,'Can add doctor',6,'add_doctor'),(22,'Can change doctor',6,'change_doctor'),(23,'Can delete doctor',6,'delete_doctor'),(24,'Can view doctor',6,'view_doctor'),(25,'Can add report',7,'add_report'),(26,'Can change report',7,'change_report'),(27,'Can delete report',7,'delete_report'),(28,'Can view report',7,'view_report'),(29,'Can add tests issue report',8,'add_testsissuereport'),(30,'Can change tests issue report',8,'change_testsissuereport'),(31,'Can delete tests issue report',8,'delete_testsissuereport'),(32,'Can view tests issue report',8,'view_testsissuereport'),(33,'Can add client test code',9,'add_clienttestcode'),(34,'Can change client test code',9,'change_clienttestcode'),(35,'Can delete client test code',9,'delete_clienttestcode'),(36,'Can view client test code',9,'view_clienttestcode'),(37,'Can add log entry',10,'add_logentry'),(38,'Can change log entry',10,'change_logentry'),(39,'Can delete log entry',10,'delete_logentry'),(40,'Can view log entry',10,'view_logentry'),(41,'Can add session',11,'add_session'),(42,'Can change session',11,'change_session'),(43,'Can delete session',11,'delete_session'),(44,'Can view session',11,'view_session'),(45,'Can add site',12,'add_site'),(46,'Can change site',12,'change_site'),(47,'Can delete site',12,'delete_site'),(48,'Can view site',12,'view_site'),(49,'Can add Token',13,'add_token'),(50,'Can change Token',13,'change_token'),(51,'Can delete Token',13,'delete_token'),(52,'Can view Token',13,'view_token'),(53,'Can add token',14,'add_tokenproxy'),(54,'Can change token',14,'change_tokenproxy'),(55,'Can delete token',14,'delete_tokenproxy'),(56,'Can view token',14,'view_tokenproxy'),(57,'Can add action',15,'add_action'),(58,'Can change action',15,'change_action'),(59,'Can delete action',15,'delete_action'),(60,'Can view action',15,'view_action'),(61,'Can add follow',16,'add_follow'),(62,'Can change follow',16,'change_follow'),(63,'Can delete follow',16,'delete_follow'),(64,'Can view follow',16,'view_follow'),(65,'Can add Moderated Object',17,'add_moderatedobject'),(66,'Can change Moderated Object',17,'change_moderatedobject'),(67,'Can delete Moderated Object',17,'delete_moderatedobject'),(68,'Can view Moderated Object',17,'view_moderatedobject'),(69,'Can add TOTP device',18,'add_totpdevice'),(70,'Can change TOTP device',18,'change_totpdevice'),(71,'Can delete TOTP device',18,'delete_totpdevice'),(72,'Can view TOTP device',18,'view_totpdevice'),(73,'Can add client height',19,'add_clientheight'),(74,'Can change client height',19,'change_clientheight'),(75,'Can delete client height',19,'delete_clientheight'),(76,'Can view client height',19,'view_clientheight');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `authtoken_token`
--

DROP TABLE IF EXISTS `authtoken_token`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `authtoken_token` (
  `key` varchar(40) NOT NULL,
  `created` datetime(6) NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`key`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `authtoken_token_user_id_35299eff_fk_main_site_user_id` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `authtoken_token`
--

LOCK TABLES `authtoken_token` WRITE;
/*!40000 ALTER TABLE `authtoken_token` DISABLE KEYS */;
INSERT INTO `authtoken_token` VALUES ('3ecc865ad60d97fe3b0e682d422878419e176b55','2024-02-27 22:16:34.147766',5),('b8443fa21069c47a9e5c64a3ac30870f5d5617a3','2024-02-08 14:54:59.412359',3),('e913cd84d48baa0e57354daa5d45285adeb4b76b','2022-11-21 21:33:32.582288',1),('eda36693e51b2b7674566097dfb127cc6bd2c6e5','2024-02-21 22:38:54.731691',4);
/*!40000 ALTER TABLE `authtoken_token` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_main_site_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_main_site_user_id` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
INSERT INTO `django_admin_log` VALUES (1,'2024-02-01 11:12:02.849976','1',' (root)',3,'',18,1),(2,'2024-02-01 11:14:04.474642','2','ren2',1,'[{\"added\": {}}]',4,1),(3,'2024-02-01 12:30:45.719412','2','ren2',3,'',4,1),(4,'2024-02-01 12:30:56.362499','1','r_u4@hotmail.com',2,'[{\"changed\": {\"fields\": [\"Username\", \"First name\", \"Last name\", \"Role\", \"Mobile\"]}}]',4,1),(5,'2024-02-01 12:31:36.346020','1','root',2,'[{\"changed\": {\"fields\": [\"Username\"]}}]',4,1),(6,'2024-02-01 12:48:40.395480','2','jhjkh',2,'[{\"changed\": {\"fields\": [\"Height\"]}}]',5,1),(7,'2024-02-01 13:45:03.099987','2','jhjkh',2,'[{\"changed\": {\"fields\": [\"Height\"]}}]',5,1),(8,'2024-02-04 14:43:37.382182','2','190',1,'[{\"added\": {}}]',19,1),(9,'2024-02-08 14:54:59.413749','3','rami',1,'[{\"added\": {}}]',4,1),(10,'2024-02-08 14:55:06.377582','3','rami',2,'[{\"changed\": {\"fields\": [\"Role\"]}}]',4,1),(11,'2024-02-08 14:56:52.355415','3','rami',2,'[{\"changed\": {\"fields\": [\"Staff status\", \"Superuser status\"]}}]',4,1),(12,'2024-02-22 18:32:43.819303','3',' (rami)',3,'',18,1),(13,'2024-02-22 18:42:54.343409','5',' (rami)',3,'',18,1),(14,'2024-02-22 18:47:39.202554','6',' (rami)',3,'',18,1),(15,'2024-02-22 19:02:16.950747','7',' (rami)',3,'',18,1);
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (15,'actstream','action'),(16,'actstream','follow'),(10,'admin','logentry'),(2,'auth','group'),(1,'auth','permission'),(13,'authtoken','token'),(14,'authtoken','tokenproxy'),(3,'contenttypes','contenttype'),(5,'main_site','client'),(19,'main_site','clientheight'),(9,'main_site','clienttestcode'),(6,'main_site','doctor'),(7,'main_site','report'),(8,'main_site','testsissuereport'),(4,'main_site','user'),(17,'moderation','moderatedobject'),(18,'otp_totp','totpdevice'),(11,'sessions','session'),(12,'sites','site');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=51 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2022-11-09 20:29:15.649173'),(2,'contenttypes','0002_remove_content_type_name','2022-11-09 20:29:15.738938'),(3,'auth','0001_initial','2022-11-09 20:29:16.001895'),(4,'auth','0002_alter_permission_name_max_length','2022-11-09 20:29:16.063046'),(5,'auth','0003_alter_user_email_max_length','2022-11-09 20:29:16.071128'),(6,'auth','0004_alter_user_username_opts','2022-11-09 20:29:16.078730'),(7,'auth','0005_alter_user_last_login_null','2022-11-09 20:29:16.086193'),(8,'auth','0006_require_contenttypes_0002','2022-11-09 20:29:16.090479'),(9,'auth','0007_alter_validators_add_error_messages','2022-11-09 20:29:16.097581'),(10,'auth','0008_alter_user_username_max_length','2022-11-09 20:29:16.109186'),(11,'auth','0009_alter_user_last_name_max_length','2022-11-09 20:29:16.120528'),(12,'auth','0010_alter_group_name_max_length','2022-11-09 20:29:16.141772'),(13,'auth','0011_update_proxy_permissions','2022-11-09 20:29:16.153915'),(14,'auth','0012_alter_user_first_name_max_length','2022-11-09 20:29:16.161577'),(15,'main_site','0001_initial','2022-11-09 20:29:17.658478'),(16,'actstream','0001_initial','2022-11-09 20:29:47.137981'),(17,'actstream','0002_remove_action_data','2022-11-09 20:29:47.177478'),(18,'actstream','0003_add_follow_flag','2022-11-09 20:29:47.385409'),(19,'admin','0001_initial','2022-11-09 20:29:47.580477'),(20,'admin','0002_logentry_remove_auto_add','2022-11-09 20:29:47.606337'),(21,'admin','0003_logentry_add_action_flag_choices','2022-11-09 20:29:47.634973'),(22,'authtoken','0001_initial','2022-11-09 20:29:47.803828'),(23,'authtoken','0002_auto_20160226_1747','2022-11-09 20:29:47.891432'),(24,'authtoken','0003_tokenproxy','2022-11-09 20:29:47.899088'),(25,'moderation','0001_initial','2022-11-09 20:29:48.259742'),(26,'moderation','0002_auto_20150515_1057','2022-11-09 20:29:48.290383'),(27,'moderation','0003_rename_fields_to_be_shorter','2022-11-09 20:29:48.754500'),(28,'moderation','0004_auto_20180918_1132','2022-11-09 20:29:48.806339'),(29,'moderation','0005_auto_20190412_0442','2022-11-09 20:29:48.857388'),(30,'otp_totp','0001_initial','2022-11-09 20:29:48.985540'),(31,'otp_totp','0002_auto_20190420_0723','2022-11-09 20:29:49.143724'),(32,'sessions','0001_initial','2022-11-09 20:29:49.203832'),(33,'sites','0001_initial','2022-11-09 20:29:49.235492'),(34,'sites','0002_alter_domain_unique','2022-11-09 20:29:49.264666'),(35,'main_site','0002_clienttestcode_is_pending_clienttestcode_report','2022-11-10 17:43:25.315882'),(36,'main_site','0003_alter_clienttestcode_client_uid_and_more','2022-11-21 21:39:46.144256'),(37,'main_site','0004_remove_report_age_report_dob','2022-11-22 07:10:09.233639'),(38,'main_site','0005_client_height','2024-02-01 11:09:23.034800'),(39,'main_site','0006_remove_client_height_clientheight','2024-02-04 13:51:25.762325'),(40,'main_site','0007_clientheight_qr_code_alter_clientheight_client','2024-02-04 15:36:52.514856'),(41,'main_site','0008_client_client_uid','2024-02-04 15:43:54.542640'),(42,'main_site','0009_remove_client_client_uid','2024-02-04 16:30:31.533898'),(43,'main_site','0010_remove_clientheight_qr_code_clienttestcode_qr_code','2024-02-04 16:40:58.404300'),(44,'main_site','0011_clientheight_blood_test_uid_clientheight_qr_code_and_more','2024-02-08 13:03:39.549823'),(45,'main_site','0012_clientheight_has_report','2024-02-08 13:14:14.656844'),(46,'main_site','0013_alter_clientheight_blood_test_uid_and_more','2024-02-08 13:46:22.362101'),(47,'main_site','0014_alter_report_options_client_application_no_and_more','2024-02-22 17:30:34.073622'),(48,'main_site','0015_alter_client_mobile_alter_report_mobile_and_more','2024-02-27 22:29:37.721129'),(49,'main_site','0016_alter_client_mobile_alter_report_mobile_and_more','2024-02-27 22:29:56.294328'),(50,'main_site','0017_alter_client_mobile_alter_report_mobile_and_more','2024-02-27 22:30:02.096073');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` VALUES ('7bmhi95rbrdjfc6mjj5uclhnzbjeqill','.eJxVjMsOwiAQRf-FtSGUh4BL934DmRkGqRqalHZl_HfbpAvd3nPOfYsE61LT2nlOYxYXMYjT74ZAT247yA9o90nS1JZ5RLkr8qBd3qbMr-vh_h1U6HWrgWwOWFD57AJYjCWyKtpQIFJkyJOLxGdbjHNFD15tBqONWhttLATx-QIPyThn:1rVUsD:FCkriFxJIzHORFD8yHrYPUZn4MuwFOx3z0F7QQewrk8','2024-02-15 11:04:49.939970'),('e5cxx1moi567rc1yg8m0e9laasf4tg3t','.eJxVjMsOwiAQRf-FtSGUh4BL934DmRkGqRqalHZl_HfbpAvd3nPOfYsE61LT2nlOYxYXMYjT74ZAT247yA9o90nS1JZ5RLkr8qBd3qbMr-vh_h1U6HWrgWwOWFD57AJYjCWyKtpQIFJkyJOLxGdbjHNFD15tBqONWhttLATx-QIPyThn:1rcvKY:HzEKJBaVZieyqYIfNT8V37OpFFiYNtB3aycrAuvOoso','2024-03-06 22:44:46.836157'),('fwg13sz89v817wbd3crgr0ns9qgqhrpm','.eJxVjMsOwiAQRf-FtSGUh4BL934DmRkGqRqalHZl_HfbpAvd3nPOfYsE61LT2nlOYxYXMYjT74ZAT247yA9o90nS1JZ5RLkr8qBd3qbMr-vh_h1U6HWrgWwOWFD57AJYjCWyKtpQIFJkyJOLxGdbjHNFD15tBqONWhttLATx-QIPyThn:1oxNTk:48vpK1rvO9Sj3J7Vr7IYF4t2EaL9oaGFRwVI_Kx3ND0','2022-12-06 07:14:00.260532');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_site`
--

DROP TABLE IF EXISTS `django_site`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_site` (
  `id` int NOT NULL AUTO_INCREMENT,
  `domain` varchar(100) NOT NULL,
  `name` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_site_domain_a2e37b91_uniq` (`domain`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_site`
--

LOCK TABLES `django_site` WRITE;
/*!40000 ALTER TABLE `django_site` DISABLE KEYS */;
INSERT INTO `django_site` VALUES (1,'example.com','example.com');
/*!40000 ALTER TABLE `django_site` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_client`
--

DROP TABLE IF EXISTS `main_site_client`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_client` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created` datetime(6) NOT NULL,
  `modified` datetime(6) NOT NULL,
  `name` varchar(500) NOT NULL,
  `normalized_name` varchar(500) DEFAULT NULL,
  `age` smallint DEFAULT NULL,
  `dob` date DEFAULT NULL,
  `passport_no` varchar(20) NOT NULL,
  `date_of_issue` date NOT NULL,
  `place_of_issue` varchar(100) NOT NULL,
  `nationality` varchar(2) NOT NULL,
  `marital_status` smallint DEFAULT NULL,
  `occupation` varchar(100) NOT NULL,
  `mobile` varchar(20) NOT NULL,
  `photo` varchar(100) DEFAULT NULL,
  `status` smallint DEFAULT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `application_no` varchar(100) DEFAULT NULL,
  `letter_date` date DEFAULT NULL,
  `letter_no` varchar(100) DEFAULT NULL,
  `office_name` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `passport_no` (`passport_no`),
  KEY `main_site_client_created_by_id_1a8a5510_fk_main_site_user_id` (`created_by_id`),
  KEY `main_site_client_created_4c49457e` (`created`),
  KEY `main_site_client_status_799813dc` (`status`),
  CONSTRAINT `main_site_client_created_by_id_1a8a5510_fk_main_site_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_client`
--

LOCK TABLES `main_site_client` WRITE;
/*!40000 ALTER TABLE `main_site_client` DISABLE KEYS */;
INSERT INTO `main_site_client` VALUES (2,'2022-11-21 21:39:56.426000','2024-02-01 15:39:38.666000','jhjkh','jhjkh',NULL,'1999-11-11','7678','1999-11-11','aden','AF',0,'jkhkj','+967734605565','',1,1,NULL,NULL,NULL,NULL),(3,'2024-02-04 15:03:26.349000','2024-02-04 15:45:30.215000','3ahmed','3ahmed',NULL,NULL,'234234','2024-02-04','lahj','AL',NULL,'ewr','+967734605565','',1,1,NULL,NULL,NULL,NULL);
/*!40000 ALTER TABLE `main_site_client` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_clientheight`
--

DROP TABLE IF EXISTS `main_site_clientheight`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_clientheight` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created` datetime(6) NOT NULL,
  `modified` datetime(6) NOT NULL,
  `height` int DEFAULT NULL,
  `client_id` bigint DEFAULT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `blood_test_uid` varchar(500) DEFAULT NULL,
  `qr_code` varchar(100) DEFAULT NULL,
  `has_report` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `main_site_clientheight_client_id_e762e4cf_fk_main_site_client_id` (`client_id`),
  KEY `main_site_clientheig_created_by_id_95fbe502_fk_main_site` (`created_by_id`),
  KEY `main_site_clientheight_created_d2757ed6` (`created`),
  CONSTRAINT `main_site_clientheig_created_by_id_95fbe502_fk_main_site` FOREIGN KEY (`created_by_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `main_site_clientheight_client_id_e762e4cf_fk_main_site_client_id` FOREIGN KEY (`client_id`) REFERENCES `main_site_client` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_clientheight`
--

LOCK TABLES `main_site_clientheight` WRITE;
/*!40000 ALTER TABLE `main_site_clientheight` DISABLE KEYS */;
INSERT INTO `main_site_clientheight` VALUES (2,'2024-02-04 14:43:37.378165','2024-02-04 14:43:37.378200',190,2,1,NULL,NULL,0),(3,'2024-02-04 14:45:47.904484','2024-02-04 14:45:47.904519',164,2,1,NULL,NULL,0),(4,'2024-02-04 14:47:51.949535','2024-02-04 14:47:51.949929',164,2,1,NULL,NULL,0),(5,'2024-02-04 14:48:13.648781','2024-02-04 14:48:13.648873',164,2,1,NULL,NULL,0),(6,'2024-02-04 14:48:49.184843','2024-02-04 14:48:49.184872',170,2,1,NULL,NULL,0),(7,'2024-02-04 14:59:17.516268','2024-02-04 14:59:17.516298',150,2,1,NULL,NULL,0),(8,'2024-02-04 15:55:35.245305','2024-02-04 15:55:35.245353',30,3,1,NULL,NULL,0),(9,'2024-02-04 16:00:14.874150','2024-02-04 16:00:14.874176',55,3,1,NULL,NULL,0),(10,'2024-02-04 16:01:15.919674','2024-02-04 16:01:15.919698',44,2,1,NULL,NULL,0),(19,'2024-02-04 16:32:13.360215','2024-02-04 16:32:13.360250',77,3,1,NULL,NULL,0),(20,'2024-02-04 16:40:21.461443','2024-02-04 16:40:21.461472',55,2,1,NULL,NULL,0),(21,'2024-02-04 16:41:19.776043','2024-02-04 16:41:19.776072',90,3,1,NULL,NULL,0),(22,'2024-02-04 19:35:14.212131','2024-02-04 19:35:14.212156',190,2,1,NULL,NULL,0);
/*!40000 ALTER TABLE `main_site_clientheight` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_clienttestcode`
--

DROP TABLE IF EXISTS `main_site_clienttestcode`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_clienttestcode` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `client_uid` varchar(500) DEFAULT NULL,
  `client_id` bigint NOT NULL,
  `is_pending` tinyint(1) NOT NULL,
  `report_id` bigint DEFAULT NULL,
  `qr_code` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `main_site_clienttest_client_id_b8b1c26a_fk_main_site` (`client_id`),
  KEY `main_site_clienttest_report_id_2ce15188_fk_main_site` (`report_id`),
  CONSTRAINT `main_site_clienttest_client_id_b8b1c26a_fk_main_site` FOREIGN KEY (`client_id`) REFERENCES `main_site_client` (`id`),
  CONSTRAINT `main_site_clienttest_report_id_2ce15188_fk_main_site` FOREIGN KEY (`report_id`) REFERENCES `main_site_report` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=179 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_clienttestcode`
--

LOCK TABLES `main_site_clienttestcode` WRITE;
/*!40000 ALTER TABLE `main_site_clienttestcode` DISABLE KEYS */;
INSERT INTO `main_site_clienttestcode` VALUES (1,'293006025',2,1,NULL,NULL),(2,'427661257',2,0,2,NULL),(3,'600013398',2,1,NULL,NULL),(4,'380306787',2,1,NULL,NULL),(5,'719676561',2,1,NULL,NULL),(6,'153482683',2,1,NULL,NULL),(7,'288502079',2,1,NULL,NULL),(8,'482753571',2,1,NULL,NULL),(9,'202301920',2,1,NULL,NULL),(10,'747870466',2,1,NULL,NULL),(11,'682818377',2,1,NULL,NULL),(12,'696682261',2,1,NULL,NULL),(13,'351050467',2,1,NULL,NULL),(14,'945398580',2,1,NULL,NULL),(15,'692962373',2,1,NULL,NULL),(16,'808799082',2,1,NULL,NULL),(17,'506778909',2,1,NULL,NULL),(18,'111665382',2,1,NULL,NULL),(19,'809380966',2,1,NULL,NULL),(20,'339724866',2,1,NULL,NULL),(21,'407248058',2,1,NULL,NULL),(22,'306463946',2,1,NULL,NULL),(23,'401851848',2,1,NULL,NULL),(24,'189342243',2,1,NULL,NULL),(25,'755972806',2,1,NULL,NULL),(26,'211052275',2,1,NULL,NULL),(27,'260977608',2,1,NULL,NULL),(28,'109892289',2,1,NULL,NULL),(29,'968787169',2,1,NULL,NULL),(30,'652067616',2,1,NULL,NULL),(35,'150048453',2,1,NULL,NULL),(36,'926014294',2,1,NULL,NULL),(37,'671686472',2,1,NULL,NULL),(38,'491823996',2,1,NULL,NULL),(39,'136737042',2,1,NULL,NULL),(40,'945003887',2,1,NULL,NULL),(41,'998523192',2,1,NULL,NULL),(42,'543278963',2,1,NULL,NULL),(43,'397155014',2,1,NULL,NULL),(44,'700470275',2,1,NULL,NULL),(45,'626455291',2,1,NULL,NULL),(46,'112959062',2,1,NULL,NULL),(47,'580615597',2,1,NULL,NULL),(48,'918389296',2,1,NULL,NULL),(49,'661776199',2,1,NULL,NULL),(50,'952617518',2,1,NULL,NULL),(51,'153159353',2,1,NULL,NULL),(52,'493414136',2,1,NULL,NULL),(53,'683498334',2,1,NULL,NULL),(54,'385961768',2,1,NULL,NULL),(55,'963379252',2,1,NULL,NULL),(64,'248713944',2,1,NULL,NULL),(65,'381768085',2,1,NULL,NULL),(66,'385715467',2,1,NULL,NULL),(67,'829799175',2,1,NULL,NULL),(68,'255320235',2,1,NULL,NULL),(69,'606019490',2,1,NULL,NULL),(70,'685948396',2,1,NULL,NULL),(71,'341579426',2,1,NULL,NULL),(72,'103934961',2,1,NULL,NULL),(73,'355899751',2,1,NULL,NULL),(74,'124936567',2,1,NULL,NULL),(75,'375393491',2,1,NULL,NULL),(76,'674928565',2,1,NULL,NULL),(77,'535252989',2,1,NULL,NULL),(78,'290768264',2,1,NULL,NULL),(79,'390654293',2,1,NULL,NULL),(80,'948305000',2,1,NULL,NULL),(81,'770767718',2,1,NULL,NULL),(82,'362042264',2,1,NULL,NULL),(83,'527289227',2,1,NULL,NULL),(84,'678717056',2,1,NULL,NULL),(85,'341256588',2,1,NULL,NULL),(86,'160841683',2,1,NULL,NULL),(87,'303316700',2,1,NULL,NULL),(88,'202484556',2,1,NULL,NULL),(89,'690246556',2,1,NULL,NULL),(90,'137033303',2,1,NULL,NULL),(91,'883851118',2,1,NULL,NULL),(92,'919712921',2,1,NULL,NULL),(93,'208065272',2,1,NULL,NULL),(94,'200452983',2,1,NULL,NULL),(95,'965065441',2,1,NULL,NULL),(96,'245306172',2,1,NULL,NULL),(97,'180896253',2,1,NULL,NULL),(98,'305332717',2,1,NULL,NULL),(99,'394812818',2,1,NULL,NULL),(100,'703874294',2,1,NULL,NULL),(101,'958006697',2,1,NULL,NULL),(102,'279325231',2,1,NULL,NULL),(103,'401413038',2,1,NULL,NULL),(104,'229351911',2,1,NULL,NULL),(105,'720696203',2,1,NULL,NULL),(106,'574625293',2,1,NULL,NULL),(107,'758995254',2,1,NULL,NULL),(112,'695447969',2,1,NULL,NULL),(113,'346975477',2,1,NULL,NULL),(114,'220354163',2,1,NULL,NULL),(115,'681684314',2,1,NULL,NULL),(116,'451687732',2,1,NULL,NULL),(117,'280415573',2,1,NULL,NULL),(118,'725677707',2,1,NULL,NULL),(119,'466566323',2,1,NULL,NULL),(120,'626274954',2,1,NULL,NULL),(123,'619731646',2,1,NULL,NULL),(124,'352439400',2,1,NULL,NULL),(125,'124867975',2,1,NULL,NULL),(126,'935198643',2,1,NULL,NULL),(127,'702322266',2,1,NULL,NULL),(128,'456103211',2,1,NULL,NULL),(129,'414981808',2,1,NULL,NULL),(130,'379695631',2,1,NULL,NULL),(131,'927856919',2,1,NULL,NULL),(132,'496790285',2,1,NULL,NULL),(133,'420218826',2,1,NULL,NULL),(134,'437471680',2,1,NULL,NULL),(135,'736065237',2,1,NULL,NULL),(136,'460010857',2,1,NULL,NULL),(137,'298530015',2,1,NULL,NULL),(138,'893839615',2,1,NULL,NULL),(141,'926530019',2,1,NULL,NULL),(143,'984223316',2,1,NULL,NULL),(144,'843817615',2,1,NULL,NULL),(145,'450931753',2,1,NULL,NULL),(146,'688299403',2,1,NULL,NULL),(147,'429181332',2,1,NULL,NULL),(148,'295514150',2,1,NULL,NULL),(149,'272565654',2,1,NULL,NULL),(150,'181211877',2,1,NULL,NULL),(151,'638441468',2,1,NULL,NULL),(152,'147574287',2,1,NULL,NULL),(153,'515827628',2,1,NULL,NULL),(154,'156555471',2,1,NULL,NULL),(155,'542605369',2,1,NULL,NULL),(156,'470287972',2,1,NULL,NULL),(157,'908672182',2,1,NULL,NULL),(158,'893987002',2,1,NULL,NULL),(159,'220530958',2,1,NULL,NULL),(160,'923257408',2,1,NULL,NULL),(161,'771643345',2,1,NULL,NULL),(162,'902566106',2,1,NULL,NULL),(163,'369496215',2,1,NULL,NULL),(164,'497331392',2,1,NULL,NULL),(165,'992859060',2,1,NULL,NULL),(166,'102594859',2,1,NULL,NULL),(167,'852878722',2,1,NULL,NULL),(168,'282421176',2,1,NULL,NULL),(169,'704515471',2,1,NULL,NULL),(170,'847893579',2,1,NULL,NULL),(171,'306949727',2,1,NULL,NULL),(172,'264820470',3,1,NULL,NULL),(173,'971488976',3,1,NULL,NULL),(174,'406976391',3,1,NULL,NULL),(175,'285898307',3,1,NULL,NULL),(176,'390397172',3,1,NULL,NULL),(177,'598675477',3,1,NULL,NULL),(178,'271234711',3,1,NULL,NULL);
/*!40000 ALTER TABLE `main_site_clienttestcode` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_doctor`
--

DROP TABLE IF EXISTS `main_site_doctor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_doctor` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created` datetime(6) NOT NULL,
  `modified` datetime(6) NOT NULL,
  `name` varchar(500) NOT NULL,
  `title` varchar(100) NOT NULL,
  `status` smallint DEFAULT NULL,
  `created_by_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `main_site_doctor_created_by_id_f24fb495_fk_main_site_user_id` (`created_by_id`),
  KEY `main_site_doctor_created_99d0937f` (`created`),
  KEY `main_site_doctor_status_8f3c546d` (`status`),
  CONSTRAINT `main_site_doctor_created_by_id_f24fb495_fk_main_site_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_doctor`
--

LOCK TABLES `main_site_doctor` WRITE;
/*!40000 ALTER TABLE `main_site_doctor` DISABLE KEYS */;
INSERT INTO `main_site_doctor` VALUES (1,'2022-11-22 07:02:29.471000','2022-11-22 07:02:29.472000','d1','d',1,1);
/*!40000 ALTER TABLE `main_site_doctor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_report`
--

DROP TABLE IF EXISTS `main_site_report`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_report` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(500) NOT NULL,
  `normalized_name` varchar(500) DEFAULT NULL,
  `passport_no` varchar(20) NOT NULL,
  `date_of_issue` date NOT NULL,
  `place_of_issue` varchar(100) NOT NULL,
  `nationality` varchar(2) NOT NULL,
  `marital_status` smallint NOT NULL,
  `occupation` varchar(100) NOT NULL,
  `mobile` varchar(20) NOT NULL,
  `photo` varchar(100) DEFAULT NULL,
  `report_uid` varchar(500) DEFAULT NULL,
  `created` datetime(6) NOT NULL,
  `modified` datetime(6) NOT NULL,
  `report_date` date NOT NULL,
  `status` smallint DEFAULT NULL,
  `history_of_respiratory_diseases` tinyint(1) NOT NULL,
  `mental_illnesses` tinyint(1) NOT NULL,
  `right_eye` smallint DEFAULT NULL,
  `left_eye` smallint DEFAULT NULL,
  `other_eyes_illnesses` longtext,
  `hearing` smallint DEFAULT NULL,
  `chest_xray` smallint DEFAULT NULL,
  `ecg` smallint DEFAULT NULL,
  `clinical_examination_of_lungs` smallint DEFAULT NULL,
  `abdominal_clinical_examination` smallint DEFAULT NULL,
  `clinical_examination_of_limbs` smallint DEFAULT NULL,
  `clinical_examination_of_skin` smallint DEFAULT NULL,
  `height` int DEFAULT NULL,
  `blood_pressure` varchar(10) DEFAULT NULL,
  `general_examination_notes` longtext,
  `general_urine_examination` smallint DEFAULT NULL,
  `sugar` varchar(10) DEFAULT NULL,
  `albumin` varchar(10) DEFAULT NULL,
  `general_stool_examination` smallint DEFAULT NULL,
  `worms` varchar(10) DEFAULT NULL,
  `bacteria` varchar(10) DEFAULT NULL,
  `v_cholera` varchar(10) DEFAULT NULL,
  `hiv` smallint DEFAULT NULL,
  `hbsag` smallint DEFAULT NULL,
  `hcv` smallint DEFAULT NULL,
  `vdrl` smallint DEFAULT NULL,
  `mps` smallint DEFAULT NULL,
  `b_sugar` double DEFAULT NULL,
  `b_urea` double DEFAULT NULL,
  `tbs` double DEFAULT NULL,
  `lab_tests_notes` longtext,
  `result` smallint DEFAULT NULL,
  `attachment` varchar(100) DEFAULT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `report_client_id` bigint DEFAULT NULL,
  `report_doctor_id` bigint NOT NULL,
  `dob` date DEFAULT NULL,
  `height_blood_client_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `main_site_report_created_by_id_6f097f9e_fk_main_site_user_id` (`created_by_id`),
  KEY `main_site_report_report_client_id_aba4e1ca_fk_main_site` (`report_client_id`),
  KEY `main_site_report_report_doctor_id_394b3ffe_fk_main_site` (`report_doctor_id`),
  KEY `main_site_report_passport_no_a57ef7ef` (`passport_no`),
  KEY `main_site_report_created_8ad20ad5` (`created`),
  KEY `main_site_report_status_50a4d0d0` (`status`),
  KEY `main_site_report_height_blood_client__170735e7_fk_main_site` (`height_blood_client_id`),
  CONSTRAINT `main_site_report_created_by_id_6f097f9e_fk_main_site_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `main_site_report_height_blood_client__170735e7_fk_main_site` FOREIGN KEY (`height_blood_client_id`) REFERENCES `main_site_clientheight` (`id`),
  CONSTRAINT `main_site_report_report_client_id_aba4e1ca_fk_main_site` FOREIGN KEY (`report_client_id`) REFERENCES `main_site_client` (`id`),
  CONSTRAINT `main_site_report_report_doctor_id_394b3ffe_fk_main_site` FOREIGN KEY (`report_doctor_id`) REFERENCES `main_site_doctor` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_report`
--

LOCK TABLES `main_site_report` WRITE;
/*!40000 ALTER TABLE `main_site_report` DISABLE KEYS */;
INSERT INTO `main_site_report` VALUES (1,'jhjkh','jhjkh','7678','1999-11-11','aden','AF',0,'jkhkj','+967734605565','','727593429','2022-11-22 07:10:20.193000','2022-11-22 07:10:20.193000','1999-11-11',1,0,0,0,0,'',0,0,0,0,0,0,0,NULL,'','',0,'','',0,'','','',0,0,0,0,0,NULL,NULL,NULL,'',0,'',1,2,1,'1999-11-11',NULL),(2,'jhjkh','jhjkh','7678','1999-11-11','aden','AF',0,'jkhkj','+967734605565','','836568663','2022-11-22 10:49:05.600000','2022-11-22 10:49:05.600000','1999-11-11',1,0,0,0,0,'',0,0,0,0,0,0,0,NULL,'','',0,'','',0,'','','',0,0,0,0,0,NULL,NULL,NULL,'',0,'',1,2,1,'1999-11-11',NULL);
/*!40000 ALTER TABLE `main_site_report` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_testsissuereport`
--

DROP TABLE IF EXISTS `main_site_testsissuereport`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_testsissuereport` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `issue_uid` varchar(500) DEFAULT NULL,
  `random_pin` int DEFAULT NULL,
  `qr_code` varchar(100) DEFAULT NULL,
  `created` datetime(6) NOT NULL,
  `modified` datetime(6) NOT NULL,
  `status` smallint DEFAULT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `report_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `main_site_testsissue_created_by_id_537d5935_fk_main_site` (`created_by_id`),
  KEY `main_site_testsissue_report_id_320135d5_fk_main_site` (`report_id`),
  KEY `main_site_testsissuereport_random_pin_2b1abcec` (`random_pin`),
  KEY `main_site_testsissuereport_created_086168c2` (`created`),
  KEY `main_site_testsissuereport_status_0cfad37e` (`status`),
  CONSTRAINT `main_site_testsissue_created_by_id_537d5935_fk_main_site` FOREIGN KEY (`created_by_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `main_site_testsissue_report_id_320135d5_fk_main_site` FOREIGN KEY (`report_id`) REFERENCES `main_site_report` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_testsissuereport`
--

LOCK TABLES `main_site_testsissuereport` WRITE;
/*!40000 ALTER TABLE `main_site_testsissuereport` DISABLE KEYS */;
/*!40000 ALTER TABLE `main_site_testsissuereport` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_user`
--

DROP TABLE IF EXISTS `main_site_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_user` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `role` smallint unsigned DEFAULT NULL,
  `mobile` varchar(20) NOT NULL,
  `username` varchar(50) DEFAULT NULL,
  `email` varchar(254) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `mobile` (`mobile`),
  UNIQUE KEY `username` (`username`),
  CONSTRAINT `main_site_user_chk_1` CHECK ((`role` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_user`
--

LOCK TABLES `main_site_user` WRITE;
/*!40000 ALTER TABLE `main_site_user` DISABLE KEYS */;
INSERT INTO `main_site_user` VALUES (1,'pbkdf2_sha256$390000$n8vJ6FxnWWbHirPhZcjPLS$SRv94hEzgJLJGHzKhv74fzxGpDBagHWk7/hPWtU2ixU=','2024-02-21 22:44:46.832404',1,'Rami','Olaqi',1,1,'2022-11-21 21:33:32.000000',1,'+31687832852','root',''),(3,'pbkdf2_sha256$390000$B6Q8jp6sSp6qfl2XWFogLE$m2Sj1hbPdGkBv9ywCnBom55Zlbr84D311+dClEaL+GQ=','2024-02-27 21:51:33.237003',1,'','',1,1,'2024-02-08 14:54:59.000000',1,'+967734609979','rami','r_u4@hotmail.com'),(4,'pbkdf2_sha256$390000$pdV35ksDOGzBilMXnfLxpp$uN9VHQGnBNrUWmHOPDMfrEyWqJvODWJKpuk/xVFHDAs=','2024-02-21 22:46:05.248615',0,'','',0,1,'2024-02-21 22:38:54.727296',4,'+967734678867','lab1','sdf@sdf.com'),(5,'pbkdf2_sha256$390000$xNkKePcFnN9Rmk4f5MPLwd$bBHUQYOjgvtNY+3WpfXH/8ChWMprexUR9ZrMfpmuC1Y=',NULL,0,'doc','dak',0,1,'2024-02-27 22:16:34.138599',5,'+967746563389','doc1','dfdsf@sefr.er');
/*!40000 ALTER TABLE `main_site_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_user_groups`
--

DROP TABLE IF EXISTS `main_site_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `main_site_user_groups_user_id_group_id_4eb0ad99_uniq` (`user_id`,`group_id`),
  KEY `main_site_user_groups_group_id_c897749a_fk_auth_group_id` (`group_id`),
  CONSTRAINT `main_site_user_groups_group_id_c897749a_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `main_site_user_groups_user_id_ff3309d4_fk_main_site_user_id` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_user_groups`
--

LOCK TABLES `main_site_user_groups` WRITE;
/*!40000 ALTER TABLE `main_site_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `main_site_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `main_site_user_user_permissions`
--

DROP TABLE IF EXISTS `main_site_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `main_site_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `main_site_user_user_perm_user_id_permission_id_b5e135be_uniq` (`user_id`,`permission_id`),
  KEY `main_site_user_user__permission_id_419fe4d8_fk_auth_perm` (`permission_id`),
  CONSTRAINT `main_site_user_user__permission_id_419fe4d8_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `main_site_user_user__user_id_df9b6ed9_fk_main_site` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `main_site_user_user_permissions`
--

LOCK TABLES `main_site_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `main_site_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `main_site_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `moderation_moderatedobject`
--

DROP TABLE IF EXISTS `moderation_moderatedobject`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `moderation_moderatedobject` (
  `id` int NOT NULL AUTO_INCREMENT,
  `object_pk` int unsigned DEFAULT NULL,
  `created` datetime(6) NOT NULL,
  `updated` datetime(6) NOT NULL,
  `state` smallint NOT NULL,
  `status` smallint NOT NULL,
  `on` datetime(6) DEFAULT NULL,
  `reason` longtext,
  `changed_object` text NOT NULL,
  `changed_by_id` bigint DEFAULT NULL,
  `content_type_id` int DEFAULT NULL,
  `by_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `moderation_moderated_changed_by_id_cac7f12e_fk_main_site` (`changed_by_id`),
  KEY `moderation_moderated_content_type_id_0bcb3166_fk_django_co` (`content_type_id`),
  KEY `moderation_moderatedobject_by_id_cde3669b_fk_main_site_user_id` (`by_id`),
  KEY `moderation_moderatedobject_object_pk_d6ad0cef` (`object_pk`),
  CONSTRAINT `moderation_moderated_changed_by_id_cac7f12e_fk_main_site` FOREIGN KEY (`changed_by_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `moderation_moderated_content_type_id_0bcb3166_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `moderation_moderatedobject_by_id_cde3669b_fk_main_site_user_id` FOREIGN KEY (`by_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `moderation_moderatedobject_chk_1` CHECK ((`object_pk` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `moderation_moderatedobject`
--

LOCK TABLES `moderation_moderatedobject` WRITE;
/*!40000 ALTER TABLE `moderation_moderatedobject` DISABLE KEYS */;
INSERT INTO `moderation_moderatedobject` VALUES (1,2,'2022-11-21 21:39:56.436929','2024-02-04 13:51:44.084607',0,1,'2024-02-04 13:51:44.084278',NULL,'[{\"model\": \"main_site.client\", \"pk\": 2, \"fields\": {\"created\": \"2022-11-21T21:39:56.426Z\", \"modified\": \"2024-02-01T15:39:38.666Z\", \"created_by\": 1, \"name\": \"jhjkh\", \"normalized_name\": \"jhjkh\", \"age\": null, \"dob\": \"1999-11-11\", \"passport_no\": \"7678\", \"date_of_issue\": \"1999-11-11\", \"place_of_issue\": \"aden\", \"nationality\": \"AF\", \"marital_status\": 0, \"occupation\": \"jkhkj\", \"mobile\": \"+967734605565\", \"photo\": \"\", \"status\": 1}}]',NULL,5,1),(2,1,'2022-11-22 07:02:29.481175','2022-11-22 07:02:29.541175',0,1,'2022-11-22 07:02:29.541099','Created!','[{\"model\": \"main_site.doctor\", \"pk\": 1, \"fields\": {\"created\": \"2022-11-22T07:02:29.471Z\", \"modified\": \"2022-11-22T07:02:29.472Z\", \"created_by\": 1, \"name\": \"d1\", \"title\": \"d\", \"status\": 1}}]',NULL,6,1),(3,1,'2022-11-22 07:10:20.196082','2022-11-22 07:10:20.218828',0,1,'2022-11-22 07:10:20.218780','Created!','[{\"model\": \"main_site.report\", \"pk\": 1, \"fields\": {\"name\": \"jhjkh\", \"normalized_name\": \"jhjkh\", \"dob\": \"1999-11-11\", \"passport_no\": \"7678\", \"date_of_issue\": \"1999-11-11\", \"place_of_issue\": \"aden\", \"nationality\": \"AF\", \"marital_status\": 0, \"occupation\": \"jkhkj\", \"mobile\": \"+967734605565\", \"photo\": \"\", \"report_uid\": 727593429, \"created\": \"2022-11-22T07:10:20.193Z\", \"modified\": \"2022-11-22T07:10:20.193Z\", \"created_by\": 1, \"report_doctor\": 1, \"report_client\": 2, \"report_date\": \"1999-11-11\", \"status\": 1, \"history_of_respiratory_diseases\": false, \"mental_illnesses\": false, \"right_eye\": 0, \"left_eye\": 0, \"other_eyes_illnesses\": \"\", \"hearing\": 0, \"chest_xray\": 0, \"ecg\": 0, \"clinical_examination_of_lungs\": 0, \"abdominal_clinical_examination\": 0, \"clinical_examination_of_limbs\": 0, \"clinical_examination_of_skin\": 0, \"height\": null, \"blood_pressure\": \"\", \"general_examination_notes\": \"\", \"general_urine_examination\": 0, \"sugar\": \"\", \"albumin\": \"\", \"general_stool_examination\": 0, \"worms\": \"\", \"bacteria\": \"\", \"v_cholera\": \"\", \"hiv\": 0, \"hbsag\": 0, \"hcv\": 0, \"vdrl\": 0, \"mps\": 0, \"b_sugar\": null, \"b_urea\": null, \"tbs\": null, \"lab_tests_notes\": \"\", \"result\": 0, \"attachment\": \"\"}}]',NULL,7,1),(4,2,'2022-11-22 10:49:05.608411','2022-11-22 10:49:05.653598',0,1,'2022-11-22 10:49:05.653512','Created!','[{\"model\": \"main_site.report\", \"pk\": 2, \"fields\": {\"name\": \"jhjkh\", \"normalized_name\": \"jhjkh\", \"dob\": \"1999-11-11\", \"passport_no\": \"7678\", \"date_of_issue\": \"1999-11-11\", \"place_of_issue\": \"aden\", \"nationality\": \"AF\", \"marital_status\": 0, \"occupation\": \"jkhkj\", \"mobile\": \"+967734605565\", \"photo\": \"\", \"report_uid\": 836568663, \"created\": \"2022-11-22T10:49:05.600Z\", \"modified\": \"2022-11-22T10:49:05.600Z\", \"created_by\": 1, \"report_doctor\": 1, \"report_client\": 2, \"report_date\": \"1999-11-11\", \"status\": 1, \"history_of_respiratory_diseases\": false, \"mental_illnesses\": false, \"right_eye\": 0, \"left_eye\": 0, \"other_eyes_illnesses\": \"\", \"hearing\": 0, \"chest_xray\": 0, \"ecg\": 0, \"clinical_examination_of_lungs\": 0, \"abdominal_clinical_examination\": 0, \"clinical_examination_of_limbs\": 0, \"clinical_examination_of_skin\": 0, \"height\": null, \"blood_pressure\": \"\", \"general_examination_notes\": \"\", \"general_urine_examination\": 0, \"sugar\": \"\", \"albumin\": \"\", \"general_stool_examination\": 0, \"worms\": \"\", \"bacteria\": \"\", \"v_cholera\": \"\", \"hiv\": 0, \"hbsag\": 0, \"hcv\": 0, \"vdrl\": 0, \"mps\": 0, \"b_sugar\": null, \"b_urea\": null, \"tbs\": null, \"lab_tests_notes\": \"\", \"result\": 0, \"attachment\": \"\"}}]',NULL,7,1),(5,3,'2024-02-04 15:03:26.357126','2024-02-04 15:45:51.047216',0,1,'2024-02-04 15:45:51.046951',NULL,'[{\"model\": \"main_site.client\", \"pk\": 3, \"fields\": {\"client_uid\": 193205247, \"created\": \"2024-02-04T15:03:26.349Z\", \"modified\": \"2024-02-04T15:45:30.215Z\", \"created_by\": 1, \"name\": \"3ahmed\", \"normalized_name\": \"3ahmed\", \"age\": null, \"dob\": null, \"passport_no\": \"234234\", \"date_of_issue\": \"2024-02-04\", \"place_of_issue\": \"lahj\", \"nationality\": \"AL\", \"marital_status\": null, \"occupation\": \"ewr\", \"mobile\": \"+967734605565\", \"photo\": \"\", \"status\": 1}}]',NULL,5,1);
/*!40000 ALTER TABLE `moderation_moderatedobject` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `otp_totp_totpdevice`
--

DROP TABLE IF EXISTS `otp_totp_totpdevice`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `otp_totp_totpdevice` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(64) NOT NULL,
  `confirmed` tinyint(1) NOT NULL,
  `key` varchar(80) NOT NULL,
  `step` smallint unsigned NOT NULL,
  `t0` bigint NOT NULL,
  `digits` smallint unsigned NOT NULL,
  `tolerance` smallint unsigned NOT NULL,
  `drift` smallint NOT NULL,
  `last_t` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `throttling_failure_count` int unsigned NOT NULL,
  `throttling_failure_timestamp` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `otp_totp_totpdevice_user_id_0fb18292_fk_main_site_user_id` (`user_id`),
  CONSTRAINT `otp_totp_totpdevice_user_id_0fb18292_fk_main_site_user_id` FOREIGN KEY (`user_id`) REFERENCES `main_site_user` (`id`),
  CONSTRAINT `otp_totp_totpdevice_chk_1` CHECK ((`step` >= 0)),
  CONSTRAINT `otp_totp_totpdevice_chk_2` CHECK ((`digits` >= 0)),
  CONSTRAINT `otp_totp_totpdevice_chk_3` CHECK ((`tolerance` >= 0)),
  CONSTRAINT `otp_totp_totpdevice_chk_4` CHECK ((`throttling_failure_count` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `otp_totp_totpdevice`
--

LOCK TABLES `otp_totp_totpdevice` WRITE;
/*!40000 ALTER TABLE `otp_totp_totpdevice` DISABLE KEYS */;
INSERT INTO `otp_totp_totpdevice` VALUES (2,'',0,'7e830817dd3aa03a3a0d775385043306398225fe',30,0,6,1,0,56902509,1,0,NULL),(4,'',0,'8828891b7b3313835465c2368bfe8754b933a27c',30,0,6,1,0,56951852,4,0,NULL),(8,'',1,'fe6d061b6d8cb53961e64d429f8aa66f078d4fd7',30,0,6,1,0,56969024,3,0,NULL);
/*!40000 ALTER TABLE `otp_totp_totpdevice` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2024-02-28  0:02:54
