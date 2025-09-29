-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema viajes
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `viajes` DEFAULT CHARACTER SET utf8 ;
USE `viajes` ;

-- -----------------------------------------------------
-- Table `viajes`.`usuarios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `viajes`.`usuarios` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `nombre` VARCHAR(255) NOT NULL,
    `apellido` VARCHAR(255) NOT NULL,
    `email` VARCHAR(255) NOT NULL,
    `password` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `ux_usuarios_email` (`email`)
)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `viajes`.`viajes_guardados`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `viajes`.`viajes_guardados` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `viaje` VARCHAR(255) NOT NULL,
    `destino` VARCHAR(255) NULL,
    `descripcion` TEXT NULL,
    `fecha_inicio` DATE NULL,
    `fecha_fin` DATE NULL,
    `visibilidad` ENUM('publico','privado') NOT NULL DEFAULT 'publico',
    `autor` VARCHAR(255) NULL,
    `created_at` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `usuario_id` INT NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `fk_viajes_guardados_usuarios_idx` (`usuario_id` ASC) VISIBLE,
    INDEX `ix_viajes_usuario_created` (`usuario_id`, `created_at`),
    INDEX `ix_viajes_visibilidad_created` (`visibilidad`, `created_at`),
    CONSTRAINT `fk_viajes_guardados_usuarios`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `viajes`.`usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
)
ENGINE = InnoDB;

-- -----------------------------------------------------
-- Table `viajes`.`favoritos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `viajes`.`favoritos` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `usuario_id` INT NOT NULL,
    `viaje_id` INT NOT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `ux_favoritos_usuario_viaje` (`usuario_id`, `viaje_id`),
    INDEX `fk_favoritos_usuarios1_idx` (`usuario_id` ASC) VISIBLE,
    INDEX `fk_favoritos_viajes_guardados1_idx` (`viaje_id` ASC) VISIBLE,
    CONSTRAINT `fk_favoritos_usuarios1`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `viajes`.`usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
    CONSTRAINT `fk_favoritos_viajes_guardados1`
    FOREIGN KEY (`viaje_id`)
    REFERENCES `viajes`.`viajes_guardados` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
)
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
