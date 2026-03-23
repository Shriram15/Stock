import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:fl_chart/fl_chart.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Stock AI',
      theme: ThemeData.dark(),
      home: StockPage(),
    );
  }
}

class StockPage extends StatefulWidget {
  @override
  _StockPageState createState() => _StockPageState();
}

class _StockPageState extends State<StockPage> {
  List<FlSpot> spots = [];
  String ticker = "TSLA";
  bool isLoading = false;
  String? error;

  Future<void> fetchData() async {
    setState(() {
      isLoading = true;
      error = null;
    });

    try {
      final url = "http://127.0.0.1:5000/history/$ticker";
      final res = await http.get(Uri.parse(url));

      if (res.statusCode != 200) {
        throw Exception("Failed to load data");
      }

      final data = json.decode(res.body);

      List<FlSpot> temp = [];

      for (int i = 0; i < data.length; i++) {
        temp.add(FlSpot(i.toDouble(), data[i]['price']));
      }

      setState(() {
        spots = temp;
        isLoading = false;
      });
    } catch (e) {
      setState(() {
        error = "Error loading data";
        isLoading = false;
      });
    }
  }

  @override
  void initState() {
    super.initState();
    fetchData();
  }

  @override
  Widget build(BuildContext context) {
    Color lineColor = (spots.isNotEmpty && spots.last.y >= spots.first.y)
        ? Colors.green
        : Colors.red;

    return Scaffold(
      appBar: AppBar(title: Text("📊 Stock AI"), centerTitle: true),
      body: Padding(
        padding: EdgeInsets.all(12),
        child: Column(
          children: [
            // 🔍 Search Box
            TextField(
              decoration: InputDecoration(
                hintText: "Enter ticker (TSLA / AAPL / RELIANCE.NS)",
                border: OutlineInputBorder(),
                prefixIcon: Icon(Icons.search),
              ),
              onSubmitted: (value) {
                ticker = value.toUpperCase();
                fetchData();
              },
            ),

            SizedBox(height: 15),

            // 📌 Stock Title
            Text(
              ticker,
              style: TextStyle(fontSize: 26, fontWeight: FontWeight.bold),
            ),

            SizedBox(height: 10),

            // 📊 Graph Section
            Expanded(
              child: Card(
                elevation: 6,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Padding(
                  padding: EdgeInsets.all(16),
                  child: isLoading
                      ? Center(child: CircularProgressIndicator())
                      : error != null
                      ? Center(child: Text(error!))
                      : spots.isEmpty
                      ? Center(child: Text("No Data"))
                      : LineChart(
                          LineChartData(
                            gridData: FlGridData(show: true),
                            titlesData: FlTitlesData(
                              leftTitles: AxisTitles(
                                sideTitles: SideTitles(showTitles: true),
                              ),
                              bottomTitles: AxisTitles(
                                sideTitles: SideTitles(showTitles: false),
                              ),
                            ),
                            borderData: FlBorderData(show: false),
                            lineBarsData: [
                              LineChartBarData(
                                spots: spots,
                                isCurved: true,
                                color: lineColor,
                                barWidth: 3,
                                dotData: FlDotData(show: false),
                                belowBarData: BarAreaData(
                                  show: true,
                                  color: lineColor.withOpacity(0.2),
                                ),
                              ),
                            ],
                          ),
                        ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
