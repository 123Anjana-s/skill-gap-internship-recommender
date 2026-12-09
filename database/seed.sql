-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: internship_db
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Dumping data for table `skill_resources`
--

LOCK TABLES `skill_resources` WRITE;
/*!40000 ALTER TABLE `skill_resources` DISABLE KEYS */;
INSERT INTO `skill_resources` VALUES (1,5,'W3Schools SQL Tutorial','https://www.w3schools.com/sql/'),(2,6,'W3Schools SQL Tutorial','https://www.w3schools.com/sql/'),(3,1,'Official Python Tutorial','https://docs.python.org/3/tutorial/'),(4,2,'Dev.java Learn','https://dev.java/learn/'),(5,4,'MDN Learn Web Development','https://developer.mozilla.org/en-US/docs/Learn'),(6,7,'MDN Learn Web Development','https://developer.mozilla.org/en-US/docs/Learn'),(7,8,'MDN Learn Web Development','https://developer.mozilla.org/en-US/docs/Learn'),(8,9,'React: Learn','https://react.dev/learn'),(9,10,'Node.js Learn','https://nodejs.org/en/learn'),(10,11,'Flask Tutorial','https://flask.palletsprojects.com/en/stable/tutorial/'),(11,20,'Pro Git Book','https://git-scm.com/book/en/v2'),(12,44,'Docker Get Started','https://docs.docker.com/get-started/'),(13,13,'Excel Easy','https://www.excel-easy.com/'),(14,18,'Pandas Getting Started','https://pandas.pydata.org/docs/getting_started/intro_tutorials/index.html'),(15,16,'Kaggle Learn: Intro to ML','https://www.kaggle.com/learn/intro-to-machine-learning'),(16,17,'Kaggle Learn','https://www.kaggle.com/learn'),(280,15,'Tableau free training videos','https://www.tableau.com/learn/training');
/*!40000 ALTER TABLE `skill_resources` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping data for table `skills`
--

LOCK TABLES `skills` WRITE;
/*!40000 ALTER TABLE `skills` DISABLE KEYS */;
INSERT INTO `skills` VALUES (72,'Accounting'),(82,'Agile'),(27,'Android'),(32,'Angular'),(60,'Arduino'),(62,'AutoCAD'),(57,'Automation'),(29,'AWS'),(47,'Azure'),(93,'Big Data'),(95,'Blockchain'),(39,'Bootstrap'),(79,'Business Development'),(3,'C++'),(66,'Canva'),(28,'Cloud'),(23,'Communication'),(70,'Content Marketing'),(26,'Content Writing'),(8,'CSS'),(76,'Customer Support'),(30,'Cybersecurity'),(17,'Data Analysis'),(89,'Data Entry'),(92,'Data Visualization'),(49,'Deep Learning'),(24,'Digital Marketing'),(12,'Django'),(44,'Docker'),(69,'Email Marketing'),(58,'Embedded Systems'),(97,'Ethical Hacking'),(91,'ETL'),(13,'Excel'),(21,'Figma'),(74,'Financial Modeling'),(11,'Flask'),(48,'GCP'),(20,'Git'),(71,'Google Analytics'),(7,'HTML'),(77,'Human Resources'),(65,'Illustrator'),(59,'IoT'),(2,'Java'),(4,'JavaScript'),(83,'Jira'),(35,'Kotlin'),(45,'Kubernetes'),(85,'Leadership'),(46,'Linux'),(16,'Machine Learning'),(80,'Market Research'),(61,'MATLAB'),(41,'MongoDB'),(6,'MySQL'),(96,'Networking'),(50,'NLP'),(10,'Node.js'),(19,'NumPy'),(43,'Oracle'),(18,'Pandas'),(64,'Photoshop'),(34,'PHP'),(42,'PostgreSQL'),(14,'Power BI'),(90,'Power Query'),(87,'Problem Solving'),(81,'Project Management'),(84,'Public Speaking'),(1,'Python'),(52,'PyTorch'),(9,'React'),(78,'Recruitment'),(88,'Research'),(38,'REST API'),(75,'Sales'),(53,'Scikit-learn'),(55,'Selenium'),(25,'SEO'),(68,'Social Media'),(63,'SolidWorks'),(94,'Spark'),(37,'Spring Boot'),(5,'SQL'),(54,'Statistics'),(36,'Swift'),(15,'Tableau'),(40,'Tailwind'),(73,'Tally'),(86,'Teamwork'),(51,'TensorFlow'),(56,'Testing'),(31,'TypeScript'),(22,'UI/UX'),(67,'Video Editing'),(33,'Vue');
/*!40000 ALTER TABLE `skills` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-09  9:23:40
