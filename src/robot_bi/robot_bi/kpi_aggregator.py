#!/usr/bin/env python3
"""kpi_aggregator.py — CORRIGÉ: no such column material → query fixée"""
import os,time,json,sqlite3,datetime
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

DB=os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')

class KPIAggregatorNode(Node):
    def __init__(self):
        super().__init__('kpi_aggregator_node')
        self.pub=self.create_publisher(String,'/bi/kpi_report',10)
        self.create_timer(60.0,self._aggregate)
        self.create_timer(3.0,self._first)
        self.get_logger().info('KPI Aggregator démarré ✅')

    def _first(self): self._aggregate()

    def _aggregate(self):
        today=datetime.date.today().isoformat()
        conn=None
        try:
            conn=sqlite3.connect(DB)
            # CORRIGÉ: pas de colonne material dans waste_detections par défaut
            # On vérifie d'abord si elle existe
            cols=[r[1] for r in conn.execute("PRAGMA table_info(waste_detections)").fetchall()]
            
            m=conn.execute("SELECT COUNT(*),COALESCE(AVG(coverage_pct),0),COALESCE(SUM(total_distance),0),COALESCE(AVG(battery_used),0) FROM mission_sessions WHERE date(start_time,'unixepoch')=? AND status='completed'",(today,)).fetchone()
            w=conn.execute("SELECT COUNT(*),COALESCE(SUM(is_alert),0) FROM waste_detections WHERE date(timestamp,'unixepoch')=?",(today,)).fetchone()
            a=conn.execute("SELECT COUNT(*) FROM maintenance_predictions WHERE date(timestamp,'unixepoch')=? AND anomaly_score>0.5",(today,)).fetchone()
            u=conn.execute("SELECT COUNT(*)/3600.0 FROM robot_metrics WHERE date(timestamp,'unixepoch')=?",(today,)).fetchone()

            # CORRIGÉ: query material uniquement si colonne existe
            mat_data={}
            if 'material' in cols:
                mat=conn.execute("SELECT material,COUNT(*) FROM waste_detections WHERE date(timestamp,'unixepoch')=? GROUP BY material",(today,)).fetchall()
                mat_data={r[0]:r[1] for r in mat}

            kpi={'date':today,'missions_completed':m[0] or 0,'avg_coverage':round(m[1] or 0,1),'total_distance':round(m[2] or 0,2),'avg_battery_used':round(m[3] or 0,1),'waste_total':w[0] or 0,'waste_alerts':w[1] or 0,'maintenance_alerts':a[0] or 0,'uptime_hours':round(u[0] or 0,2),'waste_by_material':mat_data,'timestamp':time.time()}

            conn.execute("INSERT OR REPLACE INTO kpi_daily(date,missions_count,total_distance,avg_coverage,waste_total,alerts_total,uptime_hours) VALUES(?,?,?,?,?,?,?)",(today,kpi['missions_completed'],kpi['total_distance'],kpi['avg_coverage'],kpi['waste_total'],kpi['waste_alerts']+kpi['maintenance_alerts'],kpi['uptime_hours']))
            conn.commit()

            msg=String(); msg.data=json.dumps(kpi)
            self.pub.publish(msg)
            self.get_logger().info(f"KPI {today}: missions={kpi['missions_completed']} cov={kpi['avg_coverage']}% dist={kpi['total_distance']}m déchets={kpi['waste_total']}")
        except Exception as e:
            self.get_logger().warn(f'Aggregation erreur: {e}')
        finally:
            if conn: conn.close()

def main(args=None):
    rclpy.init(args=args)
    node=KPIAggregatorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__': main()
