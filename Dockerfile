FROM maven:3.9.9-jdk-17-slim

WORKDIR /app

COPY pom.xml ./
COPY src ./src

RUN mvn -B -DskipTests dependency:resolve

CMD ["mvn", "test"]
