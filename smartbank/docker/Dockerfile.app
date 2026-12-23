# SmartBank web application (Spring Boot). Build context: repository root.
FROM maven:3.9.9-eclipse-temurin-17 AS build
ARG VARIANT=correct
WORKDIR /src
COPY pom.xml .
COPY smartbank-core smartbank-core
COPY smartbank-app smartbank-app
RUN if [ "$VARIANT" = "defective" ]; then P="-Pdefective"; else P=""; fi; mvn -q -B $P -DskipTests package

FROM eclipse-temurin:17-jre
ARG VARIANT=correct
ENV SPRING_PROFILES_ACTIVE=$VARIANT
WORKDIR /app
COPY --from=build /src/smartbank-app/target/smartbank-app-1.0.0.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
