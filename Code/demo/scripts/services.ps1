# The programs that start.bat runs. Ready = an address that answers when the program works.
$Services = @(
  @{ Name='tempo';      Exe='tools\tempo\tempo.exe';           Args='-config.file=config/tempo/tempo.yaml'; Ready='http://127.0.0.1:3200/ready' }
  @{ Name='prometheus'; Exe='tools\prometheus\prometheus.exe'; Args='--config.file=config/prometheus/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle'; Ready='http://127.0.0.1:9090/-/ready' }
  @{ Name='grafana';    Exe='tools\grafana\bin\grafana.exe';   Args='server --homepath tools/grafana --config config/grafana/grafana.ini'; Ready='http://127.0.0.1:3000/api/health' }
  @{ Name='practice';   Exe='.venv\Scripts\python.exe';       Args='practice/meter.py'; Ready='http://127.0.0.1:8010/metrics' }
  @{ Name='assistant';     Exe='.venv\Scripts\python.exe'; Args='sample/assistant/app.py'; Ready='http://127.0.0.1:8000/health' }
  @{ Name='order-service'; Exe='tools\jdk\bin\java.exe';   Args='-jar sample/order-service/target/order-service.jar'; Ready='http://127.0.0.1:8081/actuator/health' }
)
