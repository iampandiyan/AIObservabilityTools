# Fixed versions and checksums, so the tutorial does not change under the learner.
# name, url, checksum, algorithm, a file that exists when the tool is ready
$Tools = @(
  @('prometheus','https://github.com/prometheus/prometheus/releases/download/v3.17.0/prometheus-3.17.0.windows-amd64.zip','855e5b8faef5b332da9ee49dd18cb14eaa8e215cdccf0a7e54c3f24cec39f3d9','SHA256','prometheus.exe'),
  @('grafana','https://dl.grafana.com/grafana/release/13.4.1/grafana_13.4.1_50820429376_windows_amd64.tar.gz','01e7d5df278d1da4d50d26c22dc32d384723cdde177685500e3e2d8fe56a5dbc','SHA256','bin\grafana.exe'),
  @('tempo','https://github.com/grafana/tempo/releases/download/v3.1.2/tempo_3.1.2_windows_amd64.tar.gz','97002d9482c2ba71a69ac66c90726a19045fd6e9caa15241dfb3a59970448575','SHA256','tempo.exe'),
  @('uv','https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip','4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f','SHA256','uv.exe'),
  @('jdk','https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip','bbebea1469996b276683c9299c227b294f85c847039c82633218186a4ad4fbf2','SHA256','bin\java.exe'),
  @('maven','https://archive.apache.org/dist/maven/maven-3/3.9.16/binaries/apache-maven-3.9.16-bin.zip','ed41650d42485cfc243fad22158caf9cbb5dc408ce7a09ddb94dd42a019de929ca43065bfa450612cf12bf78b5cafa3884b96c090de326ff590448c933454af3','SHA512','bin\mvn.cmd')
)
