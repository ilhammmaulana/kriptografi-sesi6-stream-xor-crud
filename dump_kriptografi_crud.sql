-- MySQL dump 10.13  Distrib 8.0.22, for Linux (x86_64)
--
-- Host: localhost    Database: kriptografi_crud
-- ------------------------------------------------------
-- Server version	8.0.22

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
-- Current Database: `kriptografi_crud`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `kriptografi_crud` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `kriptografi_crud`;

--
-- Table structure for table `data_pribadi`
--

DROP TABLE IF EXISTS `data_pribadi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `data_pribadi` (
  `id` int NOT NULL AUTO_INCREMENT,
  `kode_subjek` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `nama_lengkap_enc` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `nik_enc` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `email_enc` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `no_hp_enc` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `alamat_enc` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `nonce_hex` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `kode_subjek` (`kode_subjek`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `data_pribadi`
--

LOCK TABLES `data_pribadi` WRITE;
/*!40000 ALTER TABLE `data_pribadi` DISABLE KEYS */;
INSERT INTO `data_pribadi` VALUES (1,'MHS-001','gY0mtcxu1MKkd8v0Aw==','e8Gg6+CXAfw0P7KTaorOcw==','6sp+idinPxb+mbTRXN2+051ET4hfqUUtpA==','HBw0na1RMNauu5o/','aJw7riacWSclO3cEP1RnymkW1HSlLuN24xqErQ==','2052e920ba21f372cdd17be5f0f104fa','2026-11-29 15:11:59','2026-11-29 15:11:59'),(2,'MHS-002','OKvyCz0Iep2pBlU=','gYt1Q7T9ZtBajYWLMPj/oQ==','xm7Q6qTDUdigXdZcuT9Fs5hEO84YGBw=','orhHLN/KmX31DdPZ','h3pLmPu0XxM6EAiKyJksLXo=','c3a1885dc4d1d9d8a4e3188fe08150e5','2026-11-29 15:11:59','2026-11-29 15:11:59');
/*!40000 ALTER TABLE `data_pribadi` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'kriptografi_crud'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-29 15:11:59
